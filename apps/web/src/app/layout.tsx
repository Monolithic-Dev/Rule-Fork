import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "RuleFork — Decision Release Lab",
  description: "Evidence-first decision review workspace for policy releases",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
