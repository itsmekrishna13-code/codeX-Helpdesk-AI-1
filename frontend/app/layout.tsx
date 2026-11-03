import type { Metadata, Viewport } from "next";
import { Noto_Sans_Devanagari, Plus_Jakarta_Sans, Roboto } from "next/font/google";
import type { ReactNode } from "react";
import "@/styles/globals.css";
import { Providers } from "@/context/Providers";
import { ErrorBoundary } from "@/components/feedback/ErrorBoundary";
import { StatusBanner } from "@/components/feedback/StatusBanner";
import { Footer } from "@/components/layout/Footer";
import { Navbar } from "@/components/layout/Navbar";
import { brand } from "@/lib/brand";
import { APP_NAME, COLLEGE_NAME } from "@/lib/constants";

const sans = Plus_Jakarta_Sans({ subsets: ["latin"], variable: "--font-sans", display: "swap" });
const roboto = Roboto({ subsets: ["latin"], variable: "--font-roboto", display: "swap", weight: ["400", "500", "700", "900"] });
const deva = Noto_Sans_Devanagari({ subsets: ["devanagari", "latin"], variable: "--font-deva", display: "swap", weight: ["400", "500", "600", "700"] });

const description = `Ask about admissions, fees, exams, timetables and notices at ${COLLEGE_NAME}. Answers come from official documents, in English, Hindi and Marathi.`;

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000"),
  title: { default: `${APP_NAME} | ${COLLEGE_NAME}`, template: `%s | ${APP_NAME}` },
  description,
  icons: { icon: brand.logo ?? "/favicon.svg" },
  openGraph: { title: `${APP_NAME} | ${COLLEGE_NAME}`, description, images: ["/og-image.png"], type: "website" },
  twitter: { card: "summary_large_image", title: APP_NAME, description, images: ["/og-image.png"] },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#F6F7FB" },
    { media: "(prefers-color-scheme: dark)", color: "#0C0F1A" },
  ],
};

// Static script (no user data): applies the saved theme before first paint so there is no light/dark flash.
const themeScript = `try{var t=localStorage.getItem("ssh.theme");if(t==="dark"||(!t&&matchMedia("(prefers-color-scheme: dark)").matches))document.documentElement.classList.add("dark")}catch(e){}`;

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" data-brand={brand.mode} className={`${sans.variable} ${deva.variable} ${roboto.variable}`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className="flex min-h-dvh flex-col">
        <Providers>
          <Navbar />
          <StatusBanner />
          <main id="main" className="flex-1">
            <ErrorBoundary>{children}</ErrorBoundary>
          </main>
          <Footer />
        </Providers>
      </body>
    </html>
  );
}
