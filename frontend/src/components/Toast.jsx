import { CheckCircle2, AlertCircle, X } from "lucide-react";

export default function Toast({ toast, onDismiss }) {
  if (!toast) return null;

  const isError = toast.type === "error";

  return (
    <div
      role="status"
      aria-live="polite"
      className={`fixed bottom-5 right-5 z-50 max-w-sm border-2 border-[#141413] shadow-stub px-4 py-3 flex items-start gap-3 ${
        isError ? "bg-[#FFADAD]" : "bg-[#CAFFBF]"
      }`}
    >
      {isError ? (
        <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
      ) : (
        <CheckCircle2 className="w-5 h-5 shrink-0 mt-0.5" />
      )}
      <p className="text-sm font-medium flex-1">{toast.message}</p>
      <button
        onClick={onDismiss}
        aria-label="Close notification"
        className="p-0.5 hover:opacity-70"
      >
        <X className="w-4 h-4" />
      </button>
    </div>
  );
}
