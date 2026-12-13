import { X } from "lucide-react";

export default function ConfirmModal({
  open,
  title,
  message,
  confirmLabel = "Confirm",
  busy = false,
  onCancel,
  onConfirm,
}) {
  if (!open) return null;

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
      <div className="bg-[#FAF7F2] border-2 border-[#141413] shadow-stub max-w-md w-full p-6">
        <div className="flex items-start justify-between gap-4 mb-3">
          <h2 className="font-display font-bold text-xl">{title}</h2>
          <button
            onClick={onCancel}
            aria-label="Close modal"
            className="p-1 border border-[#141413]"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <p className="text-sm text-[#141413]/80 mb-6">{message}</p>

        <div className="flex justify-end gap-3">
          <button
            type="button"
            disabled={busy}
            onClick={onCancel}
            className="px-4 py-2 text-sm font-semibold border-2 border-[#141413] bg-white hover:bg-[#E5E0D8] transition"
          >
            Keep It
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={onConfirm}
            className="px-4 py-2 text-sm font-bold border-2 border-[#141413] bg-[#E04F33] text-white shadow-stub-sm disabled:opacity-60"
          >
            {busy ? "Working..." : confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
}
