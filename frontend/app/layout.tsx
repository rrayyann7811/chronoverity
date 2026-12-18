import "./globals.css";
import "./analysis.css";
import { Fraunces, IBM_Plex_Sans, IBM_Plex_Mono } from "next/font/google";
import Shell from "../components/Shell";
const serif = Fraunces({ subsets: ["latin"], variable: "--serif" });
const sans = IBM_Plex_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--sans",
});
const mono = IBM_Plex_Mono({
  subsets: ["latin"],
  weight: ["400", "500"],
  variable: "--mono",
});
export const metadata = {
  title: { default: "Ask · ChronoVerity", template: "%s · ChronoVerity" },
  description:
    "Search fictional Kestrelwood policy notices by date, compare conflicting evidence and check the citations behind each answer.",
  metadataBase: new URL(
    process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000",
  ),
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      suppressHydrationWarning
      className={[serif.variable, sans.variable, mono.variable].join(" ")}
    >
      <body>
        <script
          dangerouslySetInnerHTML={{
            __html:
              'try{document.documentElement.dataset.theme=localStorage.getItem("theme")||"system"}catch{}',
          }}
        />
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
