// Go to a terminal by its hc address: the popup view of the terminal-ids mod
// (main.js picks it when opened as an overlay). Lists every live herdr-core
// terminal: ● open (it has a pane in the app), ○ not open. Type an ID such as
// t7m or macbook/t11d, ↑/↓ and Enter to go, Esc to leave. Enter on one that
// isn't open gives it a tab: in the space it was last in, else a space showing
// its folder, else a new space in its folder (on its machine).

import { View, div, svg, image } from "gpui-kit";
import { v_flex, h_flex, InputState, Input } from "gpui-base";
import { panes, spaces, terminals, run, exec, hc, checking, theme, props, closeOverlay } from "herdr";

const ROW = 34;
const SHOWN = 10;

function icon(p, size, color) {
  if (!p?.icon) return div().w(size).flex_none();
  return p.tint ? svg(p.icon).size(size).flex_none().text_color(color) : image(p.icon).w(size).h(size).flex_none();
}

const wait = (cx, ms) => new Promise((done) => cx.timer.after(ms, done));
const machineOf = (address) => (address.includes("/") ? address.slice(0, address.indexOf("/")) : null);
const isOpen = (address) => panes().some((p) => p.terminal === address);

// Every live terminal: those in panes (in space, tab, pane order), then the
// ones without a pane. `lastIn`: address → "space / tab" it was last in (hc ls).
function entries(lastIn) {
  const where = new Map();
  for (const s of spaces()) for (const t of s.tabs) where.set(t.id, { space: s, tab: t });
  const out = [];
  const seen = new Set();
  const live = new Set(terminals().filter((x) => x.state === "live").map((x) => x.address));
  for (const p of panes()) {
    if (!p.terminal || seen.has(p.terminal) || (live.size && !live.has(p.terminal))) continue;
    seen.add(p.terminal);
    const w = where.get(p.tab);
    out.push({
      address: p.terminal,
      pane: p.pane,
      program: p.program,
      status: p.status,
      cwd: p.cwd,
      label: p.name || p.title || "",
      place: w ? `${w.space.name} / ${w.tab.name}` : "",
      here: p.focused && w?.space.active && w?.tab.active,
      open: true,
    });
  }
  for (const x of terminals()) {
    if (x.state !== "live" || !x.address || seen.has(x.address)) continue;
    seen.add(x.address);
    const where = x.where ?? lastIn.get(x.address) ?? null;
    out.push({
      address: x.address,
      pane: null,
      program: x.program,
      status: x.status || null,
      cwd: x.cwd ?? null,
      label: x.name || "",
      place: where ? `was in ${where}` : x.parent ? `sub-agent of ${x.parent}` : "",
      where,
      here: false,
      open: false,
    });
  }
  return out;
}

// Where a terminal without a pane goes: the space it was last in, else one
// showing its folder, on its machine. Null: make a space.
function homeSpace(e) {
  const machine = machineOf(e.address);
  const mine = spaces().filter((s) => (s.machine ?? null) === machine);
  const name = e.where?.split(" / ")[0];
  const named = name ? mine.filter((s) => s.name === name) : [];
  if (named.length === 1) return named[0];
  if (!e.cwd) return null;
  const tabs = new Set(panes().filter((p) => p.cwd === e.cwd).map((p) => p.tab));
  return mine.find((s) => s.tabs.some((t) => tabs.has(t.id))) ?? null;
}

// Lower is better; null hides the row.
function score(e, q) {
  if (!q) return 0;
  const id = e.address.toLowerCase();
  const bare = id.slice(id.lastIndexOf("/") + 1);
  if (id === q) return 0;
  if (bare === q) return 1;
  if (id.startsWith(q) || bare.startsWith(q)) return 2;
  if (id.includes(q)) return 3;
  const text = [e.place, e.label, e.program?.name ?? "", e.cwd ?? ""].join(" ").toLowerCase();
  return text.includes(q) ? 4 : null;
}

export default class TerminalFinder extends View {
  init(_props, cx) {
    this.query = "";
    this.at = 0;
    this.input = InputState.new({ placeholder: "Terminal ID, e.g. t7m or macbook/t11d…" });
    this.input.on("change", (_e, cx) => {
      this.query = this.input.value();
      this.at = 0;
      cx.notify();
    });
    this.input.on("submit", (_e, cx) => this.go(this.rows()[this.at], cx));
    this.input.focus();
    this.handle = cx.focus_handle();
    this.lastIn = new Map();
    if (checking()) return;
    cx.timer.after(600, () => this.input.focus());
    cx.spawn(async (cx) => {
      try {
        const r = await hc(["ls", "--json"]);
        if (r.code !== 0) return;
        for (const x of JSON.parse(r.stdout).terminals ?? []) if (x.where) this.lastIn.set(x.address, x.where);
        cx.notify();
      } catch {}
    });
  }

  dismiss() {
    closeOverlay(props().overlay);
  }

  rows() {
    // Accept a pasted "hc read t7m" or stray spaces.
    const q = this.query.trim().toLowerCase().split(/\s+/).pop() ?? "";
    return entries(this.lastIn)
      .map((e, i) => ({ e, i, s: score(e, q) }))
      .filter((r) => r.s !== null)
      .sort((a, b) => a.s - b.s || a.i - b.i)
      .map((r) => r.e);
  }

  go(e, cx) {
    if (!e || this.busy) return;
    if (e.open) {
      this.dismiss();
      run("pane.focus", { terminal: e.address });
      return;
    }
    const space = homeSpace(e);
    if (space) {
      this.dismiss();
      run("space.select", { id: space.id });
      run("terminal.keep", { terminal: e.address, place: "tab" });
      return;
    }
    // A new space starts with a shell of its own: keep ours beside it, then close that one.
    this.busy = `Opening ${e.address} in a new space…`;
    cx?.notify();
    cx?.spawn(async (cx) => {
      try {
        const args = { folder: e.cwd ?? "", machine: machineOf(e.address) ?? "", focus: true };
        const r = await exec("herdr-app", ["do", "space.new", JSON.stringify(args)]);
        const made = JSON.parse(r.stdout || "{}");
        if (r.code !== 0 || !made.tab) throw new Error(r.stderr || r.stdout || "space.new failed");
        run("terminal.keep", { terminal: e.address, place: "tab" });
        for (let i = 0; i < 50 && !isOpen(e.address); i++) await wait(cx, 100);
        if (isOpen(e.address)) run("tab.close", { id: made.tab, confirmed: true });
        this.dismiss();
      } catch (err) {
        this.busy = null;
        this.error = `Couldn't open ${e.address}: ${String(err?.message ?? err).trim()}`;
        cx.notify();
      }
    });
  }

  render() {
    const t = theme();
    const rows = this.rows();
    this.at = Math.max(0, Math.min(this.at, rows.length - 1));
    // A window of rows that always holds the selection.
    const first = Math.max(0, Math.min(this.at - Math.floor(SHOWN / 2), rows.length - SHOWN));
    const shown = rows.slice(first, first + SHOWN);
    const move = (by, cx) => {
      if (!rows.length) return;
      this.at = (this.at + by + rows.length) % rows.length;
      cx.notify();
    };

    const row = (e, i) => {
      const on = i === this.at;
      const tag = e.status === "blocked" ? "needs you" : e.status === "working" ? "working" : e.status === "done" ? "finished" : null;
      return h_flex()
        .id(`tf-${e.address}`)
        .h(ROW)
        .flex_none()
        .mx(4)
        .px(10)
        .gap(10)
        .items_center()
        .rounded(7)
        .cursor_pointer()
        .when(on, (el) => el.bg(t.hover))
        .hover((s) => s.bg(t.hover))
        .on_click((_ev, cx) => this.go(e, cx))
        .child(div().w(12).flex_none().text_size(11).text_color(e.open ? t.accent : t.dim).child(e.open ? "●" : "○"))
        .child(div().w(110).flex_none().truncate().font_family("monospace").text_color(t.foreground).when(e.here, (d) => d.font_semibold()).child(e.address))
        .child(icon(e.program, 14, t.muted))
        .child(div().w(90).flex_none().truncate().text_size(12).text_color(t.muted).child(e.program?.name ?? ""))
        .child(div().flex_1().truncate().text_size(12).text_color(t.dim).child(e.place))
        .when(Boolean(tag), (el) => el.child(div().flex_none().text_size(11).text_color(t[e.status] ?? t.dim).child(tag)))
        .when(e.here, (el) => el.child(div().flex_none().text_size(11).text_color(t.dim).child("here")))
        .when(!e.open, (el) => el.child(div().flex_none().text_size(11).text_color(t.dim).child(on ? "Enter to open" : "not open")));
    };

    return v_flex()
      .id("terminal-finder")
      .track_focus(this.handle)
      .w_full()
      .min_h(0)
      .p(18)
      .gap(10)
      .bg(t.popover)
      .text_size(13)
      .on_key_down((e, cx) => {
        if (e.key === "escape") return this.dismiss();
        if (e.key === "down") move(1, cx);
        else if (e.key === "up") move(-1, cx);
        else return;
        cx.stop_propagation();
      })
      .child(h_flex().items_center()
        .child(div().flex_1().text_size(15).font_semibold().text_color(t.foreground).child("Go to terminal"))
        .child(div().id("tf-esc").px(6).py(2).rounded(5).text_size(11).text_color(t.dim).cursor_pointer()
          .hover((s) => s.bg(t.hover).text_color(t.foreground)).on_click(() => this.dismiss()).child("Esc")))
      .child(h_flex().h(36).flex_none().px(10).gap(8).items_center().rounded(9).border_1().border_color(t.accent).bg(t.background)
        .child(svg("mods/terminal-ids/search.svg").size(15).text_color(t.dim))
        .child(Input.new(this.input).flex_1().h_full().text_size(12.8).text_color(t.foreground)))
      .when(Boolean(this.busy || this.error), (el) => el.child(div().px(4).text_size(12)
        .text_color(this.error ? t.blocked : t.muted).child(this.error ?? this.busy)))
      .child(v_flex()
        .id("tf-list")
        .min_h(0)
        .mb(6)
        .on_scroll_wheel((e, cx) => move(e.delta.y < 0 ? 1 : e.delta.y > 0 ? -1 : 0, cx))
        .when(!rows.length, (el) => el.child(div().px(14).py(8).text_size(12).text_color(t.dim).child(`No terminal matches “${this.query.trim()}”.`)))
        .children(shown.map((e, k) => row(e, first + k)))
        .when(rows.length > SHOWN, (el) => el.child(div().px(14).pt(6).text_size(11).text_color(t.dim).child(`${this.at + 1} of ${rows.length}`))));
  }
}
