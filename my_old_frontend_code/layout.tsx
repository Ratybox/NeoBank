import type { Metadata } from "next";
import { Outfit } from "next/font/google";
import "./globals.css";

const outfit = Outfit({
  variable: "--font-outfit",
  subsets: ["latin"],
  weight: ["300", "400", "500", "600", "700"],
});

export const metadata: Metadata = {
  title: "Tafsut - Dashboard Foresterie Algérie",
  description: "Plateforme de visualisation et d'analyse de la couverture végétale en Algérie utilisant l'indice NDVI",
  keywords: ["foresterie", "Algérie", "NDVI", "végétation", "environnement", "dashboard"],
  authors: [{ name: "Tafsut Team" }],
  openGraph: {
    title: "Tafsut - Forest Monitoring Dashboard",
    description: "Visualisation de la couverture forestière en Algérie",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="fr" suppressHydrationWarning>
      <head>
        <link rel="icon" href="/favicon.ico" />
      </head>
      <body
        className={`${outfit.variable} font-sans antialiased`}
        style={{
          fontFamily: "var(--font-outfit), system-ui, sans-serif",
        }}
      >
        {children}
      </body>
    </html>
  );
}
