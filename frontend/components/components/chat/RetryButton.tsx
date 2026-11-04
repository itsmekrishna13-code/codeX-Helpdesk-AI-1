"use client";
import { RotateCcw } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { Button } from "@/components/ui/Button";

export function RetryButton({ onClick }: { onClick: () => void }) {
  const { t } = useLanguage();
  return (
    <Button variant="secondary" size="sm" onClick={onClick}>
      <RotateCcw className="h-3.5 w-3.5" aria-hidden />
      {t("chat.retry")}
    </Button>
  );
}
