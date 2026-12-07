// cmd-alt-left (keys.json "global": "mod.open:pane-edge-left")
// Go to the pane on the left; past the leftmost pane, jump to the previous tab
// and land on its rightmost pane.

import { div, View } from "gpui-kit";
import { checking, closeOverlay, focused, props, run } from "herdr";

const DIRECTION = "left";
const TAB_COMMAND = "tab.prev";
const BACK = "right";

async function moved(cx, direction) {
  const before = focused()?.pane;
  run("pane.go", { direction });
  await cx.sleep(1);
  return focused()?.pane !== before;
}

export default class PaneEdgeLeft extends View {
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
