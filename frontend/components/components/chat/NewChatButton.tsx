"use client";
import { SquarePen } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { Button } from "@/components/ui/Button";

export function NewChatButton({ onClick, className }: { onClick: () => void; className?: string }) {
  const { t } = useLanguage();
  return (
    <Button variant="secondary" size="sm" onClick={onClick} className={className}>
      <SquarePen className="h-4 w-4" aria-hidden />
      {t("chat.new")}
    </Button>
  );
}
