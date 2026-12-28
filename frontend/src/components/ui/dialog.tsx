import { X } from "lucide-react";
import { Dialog as Radix } from "radix-ui";
import { type ReactNode, useState } from "react";

interface Props {
  title: string;
  description?: string;
  onClose: () => void;
  /** Something is being saved: closing now would hide how it ends. */
  busy?: boolean;
  children: ReactNode;
}

/** Mounted while open. Radix keeps the focus inside; it goes back to what opened the dialog. */
export function Dialog({ title, description, onClose, busy = false, children }: Props) {
  const [opener] = useState(() => document.activeElement);
  return (
    <Radix.Root open onOpenChange={(open) => !open && !busy && onClose()}>
      <Radix.Portal>
        <Radix.Overlay className="fixed inset-0 z-40 bg-[rgb(5_20_16/0.66)]" />
        <Radix.Content
          className="fixed inset-x-3 top-1/2 z-50 mx-auto max-h-[calc(100dvh-24px)] max-w-2xl -translate-y-1/2 overflow-y-auto overscroll-contain rounded-2xl bg-page text-ink"
          onCloseAutoFocus={(event) => {
            event.preventDefault(); // Radix would look for a trigger button, and there is none
            if (opener instanceof HTMLElement) opener.focus();
          }}
          {...(description ? {} : { "aria-describedby": undefined })}
        >
          <div className="sticky top-0 z-10 flex items-start justify-between gap-4 border-b border-line bg-page px-5 pt-4 pb-3 sm:px-8">
            <div>
              <Radix.Title className="pt-1.5">{title}</Radix.Title>
              {description && (
                <Radix.Description className="mt-1 text-sm text-soft">
                  {description}
                </Radix.Description>
              )}
            </div>
            <Radix.Close className="grid size-11 flex-none place-items-center" aria-label="Đóng" disabled={busy}>
              <X aria-hidden="true" />
            </Radix.Close>
          </div>
          <div className="px-5 pt-5 pb-7 sm:px-8">{children}</div>
        </Radix.Content>
      </Radix.Portal>
    </Radix.Root>
  );
}
