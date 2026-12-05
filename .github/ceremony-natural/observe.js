(() => {
  const events = [];
  const ids = new WeakMap();
  let seq = 0,
    armed = false;
  function buttonId(b) {
    if (!b) return null;
    if (!ids.has(b)) ids.set(b, ++seq);
    return ids.get(b);
  }
  function state() {
    const dlg = document.querySelector("openclaw-modal-dialog.openclaw-id-setup-dialog");
    const body = dlg?.querySelector("[data-step]");
    const step = body?.getAttribute("data-step");
    const b = step === "name" ? body.querySelector("button.btn.primary") : null;
    return { step: step ?? null, b };
  }
  function emit(e) {
    events.push(e);
    if (events.length > 72) events.shift();
  }
  window.__idMenuTraceMark = (kind, guard, settled) => emit({ kind, guard, settled });
  for (const kind of [
    "pointerdown",
    "pointerup",
    "pointercancel",
    "mousedown",
    "mouseup",
    "click",
    "focusin",
    "focusout",
  ]) {
    document.addEventListener(
      kind,
      (e) => {
        const { step, b } = state();
        if (step === "name") armed = true;
        if (!armed || (step !== "name" && kind !== "pointerup" && kind !== "click")) return;
        if (step && step !== "name") return;
        const target = e.composedPath()[0];
        const button = target instanceof Element ? target.closest("button") : null;
        emit({
          kind,
          step,
          time: e.timeStamp,
          trusted: e.isTrusted,
          targetTag: target instanceof Element ? target.localName : null,
          targetButton: buttonId(button),
          continueButton: buttonId(b),
          connected: b?.isConnected ?? null,
          disabled: b?.disabled ?? null,
          x: e instanceof MouseEvent ? e.clientX : null,
          y: e instanceof MouseEvent ? e.clientY : null,
        });
      },
      { capture: true, passive: true },
    );
  }
  window.__idMenuReadTrace = () => {
    const { step, b } = state();
    const rpc = window.openclawControlUiE2eGateway;
    return {
      events,
      step,
      button: buttonId(b),
      available:
        document.querySelector("#openclaw-id-name-status")?.textContent?.includes("Available:") ??
        false,
      authority: (rpc?.requests ?? [])
        .filter((x) => x.method === "openclawId.authority")
        .map((x) =>
          ["account_link_code", "check_name", "prepare", "commit"].includes(x.params?.action)
            ? x.params.action
            : "other",
        ),
      sockets: (rpc?.socketStates?.() ?? []).map((x) => x.readyState),
    };
  };
})();
