import { useEffect, useId, useRef, useState } from "react";
import api from "../services/api";
export type Suggestion = {
  kind: string; value: string; label: string;
  count?: number; job_id?: number; detail?: string;
};
type Props = {
  kind: "role" | "company" | "location" | "skill" | "job" | "all";
  label: string; value: string; placeholder?: string;
  onChange: (value: string) => void;
  onSelect?: (item: Suggestion) => void;
  disabled?: boolean;
};
export default function SmartAutocomplete({kind, label, value, placeholder, onChange, onSelect, disabled}: Props) {
  const id = useId();
  const ref = useRef<HTMLDivElement>(null);
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState<Suggestion[]>([]);
  const [active, setActive] = useState(-1);
  const [status, setStatus] = useState("idle");
  useEffect(() => {
    if (!open || disabled) return;
    const controller = new AbortController();
    setStatus("loading"); setItems([]); setActive(-1);
    const timer = window.setTimeout(async () => {
      try {
        const {data} = await api.get<{suggestions: Suggestion[]}>("/api/discovery/suggestions", {
          params: {kind, q: value.trim(), limit: 10}, signal: controller.signal
        });
        if (!controller.signal.aborted) {setItems(data.suggestions); setStatus("ready");}
      } catch {
        if (!controller.signal.aborted) setStatus("error");
      }
    }, 200);
    return () => {window.clearTimeout(timer); controller.abort();};
  }, [open, kind, value, disabled]);
  useEffect(() => {
    const close = (event: PointerEvent) => {
      if (!ref.current?.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener("pointerdown", close);
    return () => document.removeEventListener("pointerdown", close);
  }, []);
  useEffect(() => {
    if (active >= 0) document.getElementById(id + "-" + active)?.scrollIntoView({block: "nearest"});
  }, [id, active]);
  function pick(item: Suggestion) {
    onChange(item.value); onSelect?.(item); setOpen(false); setActive(-1);
  }
  return <div className="smart-field" ref={ref}>
    <label htmlFor={id}>{label}</label>
    <input id={id} type="text" role="combobox" autoComplete="off"
      aria-autocomplete="list" aria-expanded={open} aria-controls={id+"-list"}
      aria-activedescendant={open && active >= 0 ? id+"-"+active : undefined}
      disabled={disabled} maxLength={255} value={value} placeholder={placeholder}
      onFocus={() => setOpen(true)} onClick={() => setOpen(true)}
      onChange={e => {onChange(e.target.value); setItems([]); setStatus("loading"); setOpen(true); setActive(-1);}}
      onBlur={() => setOpen(false)}
      onKeyDown={e => {
        if (e.key === "Escape" || e.key === "Tab") {setOpen(false); return;}
        if (e.key === "ArrowDown" || e.key === "ArrowUp") {
          e.preventDefault(); setOpen(true);
          setActive(i => items.length ? (e.key === "ArrowDown" ? Math.min(i+1, items.length-1) : Math.max(i-1,0)) : -1);
        }
        if (e.key === "Enter" && open && active >= 0 && items[active]) {e.preventDefault(); pick(items[active]);}
      }}/>
    {open && <div className="smart-popup">
      <div className="smart-list" id={id+"-list"} role="listbox" aria-label={label}>
        {items.map((item, i) => <div key={item.kind+":"+item.value+":"+item.job_id}
          id={id+"-"+i} role="option" aria-selected={i===active} className={"smart-option "+(i===active?"highlight":"")}
          onMouseDown={e=>e.preventDefault()} onClick={()=>pick(item)}>
          <span><strong>{item.label}</strong><small>{item.detail || (item.kind === "role" ? "Job role" : item.kind)}</small></span>
          {item.count != null && <small>{item.count} listings</small>}
        </div>)}
      </div>
      <div className="smart-status" role="status">{status==="loading"?"Finding suggestions…":status==="error"?"Suggestions unavailable. Check the backend.":items.length===0?"No suggestions in current listings. Try another term.":"Choose a suggestion or keep typing."}</div>
    </div>}
  </div>;
}
