import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = { title: "RuleFork local reasoning preview" };

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
