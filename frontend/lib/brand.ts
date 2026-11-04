// Brand switch. NEXT_PUBLIC_BRAND=college shows the real college branding; anything else is the anonymous
// "Sample University" version. The real-name content lives ONLY in /brand-college so it can be deleted
// for an anonymous submission (see docs/BRANDING.md and `npm run check:anon -- --strict`).

import { collegeBrand } from "brand-college-module";

export interface BrandLink {
  label: string;
  href: string; // "/path" = inside this app, "https://..." = external
  children?: BrandLink[];
}

export interface BrandImage {
  src: string; // served from /public
  alt: string;
}
export interface BrandSlide extends BrandImage {
  href?: string; // makes the whole banner a link
}
export interface BrandGalleryItem extends BrandImage {
  caption: string;
}

export interface Brand {
  mode: "sample" | "college";
  name: string;
  shortName: string;
  site?: string;
  tagline?: string;
  heroTitle?: string;
  heroBody?: string;
  topLinks: BrandLink[];
  nav: BrandLink[];
  applyLink?: BrandLink;
  facts: { value: string | number; label: string }[];
  quickLinks: { title: string; body: string; href: string }[];
  overviewTitle?: string;
  overview: string[];
  footerGroups: { title: string; links: BrandLink[] }[];
  social: BrandLink[];
  noticesLink?: string;
  logo?: string;
  slides?: BrandSlide[];
  gallery?: BrandGalleryItem[];
  overviewImage?: BrandImage;
}

const sample: Brand = {
  mode: "sample",
  name: "Sample University",
  shortName: "Sample University",
  topLinks: [],
  nav: [],
  facts: [],
  quickLinks: [],
  overview: [],
  footerGroups: [],
  social: [],
};

// "brand-college-module" is aliased in next.config.js to the real /brand-college folder (college brand on and the
// folder present) or to a stub. So the build never breaks when the folder is deleted for an anonymous submission.
export const brand: Brand = process.env.NEXT_PUBLIC_BRAND === "college" && collegeBrand ? collegeBrand : sample;
