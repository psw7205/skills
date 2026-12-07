// cmd-alt-right (keys.json "global": "mod.open:pane-edge-right")
// Go to the pane on the right; past the rightmost pane, jump to the next tab
// and land on its leftmost pane.

import { div, View } from "gpui-kit";
import { checking, closeOverlay, focused, props, run } from "herdr";

const DIRECTION = "right";
const TAB_COMMAND = "tab.next";
const BACK = "left";

async function moved(cx, direction) {
  const before = focused()?.pane;
  run("pane.go", { direction });
  await cx.sleep(1);
  return focused()?.pane !== before;
}

export default class PaneEdgeRight extends View {
  init(_props, cx) {
    const overlay = props()?.overlay;
    if (checking()) return;
    cx.spawn(async (cx) => {
      try {
        if (await moved(cx, DIRECTION)) return;
        const tab = focused()?.tab;
        run(TAB_COMMAND);
        await cx.sleep(1);
        if (focused()?.tab === tab) return;
        for (let i = 0; i < 50 && (await moved(cx, BACK)); i++);
      } finally {
        if (overlay) closeOverlay(overlay);
      }
    });
  }

  render() {
    return div();
  }
}
