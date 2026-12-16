import { useEffect, useRef, type ReactNode } from "react";

export interface ModalProps {
  labelledBy: string;
  children: ReactNode;
  /** 지정하면 Esc 로 닫을 수 있다 */
  onClose?: () => void;
  variant?: "sheet" | "center";
}

const FOCUSABLE = 'button:not([disabled]), a[href], [tabindex]:not([tabindex="-1"])';

/** 대화상자: 열릴 때 안으로 초점을 옮기고, Tab 이 밖으로 나가지 않으며, 닫히면 원래 자리로 돌려준다 */
export function Modal({ labelledBy, children, onClose, variant = "sheet" }: ModalProps) {
  const ref = useRef<HTMLDivElement>(null);
  const closeRef = useRef(onClose);
  closeRef.current = onClose;

  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null;
    const first = ref.current?.querySelector<HTMLElement>("[data-autofocus]") ?? ref.current?.querySelector<HTMLElement>(FOCUSABLE);
    first?.focus();
    return () => previous?.focus?.();
  }, []);

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Escape" && closeRef.current) {
      e.stopPropagation();
      closeRef.current();
      return;
    }
    if (e.key !== "Tab" || !ref.current) return;
    const items = [...ref.current.querySelectorAll<HTMLElement>(FOCUSABLE)];
    if (items.length === 0) return;
    const first = items[0];
    const last = items[items.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  };

  return (
    <div className={`modal-scrim modal-${variant}`} onKeyDown={onKeyDown}>
      <div ref={ref} role="dialog" aria-modal="true" aria-labelledby={labelledBy} className="modal-panel">
        {children}
      </div>
    </div>
  );
}
