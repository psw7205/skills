// cmd-shift-k (keys.json "global": "mod.open:quick-prompts")
// Opens a top popup listing prompts from prompts.json. Press 1-9, ↑/↓ + Enter,
// or click a row to paste into the focused agent and press Enter, then close.

import { View, div } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { agents, appHome, checking, closeOverlay, focused, hc, notify, props, readTextFile, run, theme } from "herdr";

const SENDABLE = new Set(["idle", "done", "working"]);

// The focused terminal, only when it is an agent that can take a message now.
// Plain shells and pre-start dialogs (update, hook trust) report no status and
// are left out, so Enter never lands on a dialog's default choice.
function target() {
  const address = focused()?.terminal;
  const agent = address && agents().find((a) => a.address === address);
  return agent && SENDABLE.has(agent.status) ? agent : null;
}

export default class QuickPrompts extends View {
  init(_props, cx) {
    this.prompts = [];
    this.at = 0;
    this.job = null;
    this.handle = cx.focus_handle();
    this.handle.focus();
    if (checking()) return;
    cx.spawn(async (cx) => {
      try {
        this.prompts = JSON.parse(await readTextFile(`${appHome()}/mods/quick-prompts/prompts.json`) ?? "[]");
      } catch (e) {
        notify({ title: "quick-prompts", body: `prompts.json: ${e}`, level: "error" });
      }
      cx.notify();
    });
  }

  close() {
    const overlay = props()?.overlay;
    if (overlay) closeOverlay(overlay);
  }

  finish(job, cx, error) {
    if (this.job !== job) return;
    this.job = null;
    cx.notify();
    if (error) notify({ title: "quick-prompts", body: error, level: "error" });
    this.close();
  }

  // Not `hc send`: since herdr-core 0.1.20 it holds while the person has an unsent
  // draft (draft_wait, up to 60 s), and a mod's exec is killed at 30 s, which cancels
  // the send. Paste through the app at once instead; only Enter goes through
  // `hc keys`, which presses it after ~3 s without person input in that terminal
  // (a click on the pane counts), and that pause cannot be configured.
  send(i, cx) {
    const item = this.prompts[i];
    const agent = target();
    if (!item || !agent || this.job) return;
    const job = { i };
    this.at = i;
    this.job = job;
    cx.notify();
    const saved = cx.read_from_clipboard();
    cx.write_to_clipboard(item.text);
    run("terminal.paste");
    cx.timer.after(15000, (cx) => this.finish(job, cx, `${agent.address}: pasted, but Enter is still waiting for input to stop; press Enter yourself`));
    cx.spawn(async (cx) => {
      const r = await hc(["keys", agent.address, "enter"]).catch((e) => ({ code: 1, stderr: String(e) }));
      if (saved !== undefined) cx.write_to_clipboard(saved);
      this.finish(job, cx, r.code === 0 ? null : `${agent.address}: pasted, but Enter failed: ${r.stderr.trim()}`);
    });
  }

  render() {
    const t = theme();
    const agent = target();
    const on = Boolean(agent) && !this.job;
    const n = this.prompts.length;
    if (n > 0) this.at = Math.max(0, Math.min(this.at, n - 1));

    return v_flex()
      .id("quick-prompts")
      .track_focus(this.handle)
      .w_full()
      .p(16)
      .gap(10)
      .bg(t.popover)
      .text_size(13)
      .on_key_down((e, cx) => {
        const k = e.key;
        const mod = e.modifiers.control || e.modifiers.alt || e.modifiers.platform;
        if (k === "escape") {
          this.close();
        } else if (this.job || n === 0) {
          return;
        } else if (k === "down" || (!mod && k === "j")) {
          this.at = (this.at + 1) % n;
        } else if (k === "up" || (!mod && k === "k")) {
          this.at = (this.at + n - 1) % n;
        } else if (k === "enter") {
          this.send(this.at, cx);
        } else if (!mod && k >= "1" && k <= "9") {
          const idx = Number(k) - 1;
          if (idx < n) this.send(idx, cx);
          else return;
        } else {
          return;
        }
        cx.stop_propagation();
        cx.notify();
      })
      .child(
        h_flex()
          .items_center()
          .gap(8)
          .child(div().flex_1().text_size(14).font_semibold().text_color(t.foreground).child("Quick Prompts"))
          .child(
            div()
              .text_size(11)
              .text_color(agent ? t.accent : t.dim)
              .child(agent ? `${agent.program?.name ?? "agent"} · ${agent.status}` : "에이전트 터미널에 포커스 필요"),
          )
          .child(
            div()
              .id("qp-esc")
              .px(6)
              .py(2)
              .rounded(5)
              .text_size(11)
              .text_color(t.dim)
              .cursor_pointer()
              .hover((s) => s.bg(t.hover).text_color(t.foreground))
              .on_click(() => this.close())
              .child("Esc"),
          ),
      )
      .child(
        v_flex()
          .gap(4)
          .children(
            this.prompts.map((p, i) => {
              const selected = i === this.at;
              const sending = this.job?.i === i;
              return h_flex()
                .id(`qp-${i}`)
                .h(34)
                .px(10)
                .gap(10)
                .items_center()
                .rounded(7)
                .border_1()
                .border_color(sending ? t.accent : "#00000000")
                .when(selected && !sending, (el) => el.bg(t.hover))
                .when(sending, (el) => el.bg(t.selected))
                .when(on, (el) => el.cursor_pointer().hover((s) => s.bg(t.hover)))
                .on_click((_e, cx) => this.send(i, cx))
                .child(
                  h_flex()
                    .w(20)
                    .h(20)
                    .flex_none()
                    .items_center()
                    .justify_center()
                    .rounded(5)
                    .bg(t.raised)
                    .border_1()
                    .border_color(t.border)
                    .text_size(11)
                    .text_color(on || sending ? t.muted : t.dim)
                    .child(i < 9 ? String(i + 1) : "·"),
                )
                .child(
                  div()
                    .flex_none()
                    .font_semibold()
                    .text_color(on || sending ? t.foreground : t.dim)
                    .child(sending ? `${p.label} · 보내는 중…` : p.label),
                )
                .child(
                  div()
                    .flex_1()
                    .min_w(0)
                    .truncate()
                    .text_size(11.5)
                    .text_color(t.dim)
                    .child(p.text),
                );
            }),
          ),
      )
      .child(
        div()
          .pt(2)
          .text_size(11)
          .text_color(t.dim)
          .child("1-9 바로 전송 · ↑↓ 이동 · Enter 전송 · Esc 닫기"),
      );
  }
}
