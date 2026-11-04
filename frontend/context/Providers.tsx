"use client";
import type { ReactNode } from "react";
import { ThemeProvider } from "./ThemeContext";
import { LanguageProvider } from "./LanguageContext";
import { ToastProvider } from "@/components/ui/Toast";
import { WidgetProvider } from "@/components/chat/ChatWidget";

export function Providers({ children }: { children: ReactNode }) {
  return (
    <ThemeProvider>
      <LanguageProvider>
        <ToastProvider>
          <WidgetProvider>{children}</WidgetProvider>
        </ToastProvider>
      </LanguageProvider>
    </ThemeProvider>
  );
}
