import type { Brand, BrandLink, BrandImage, BrandSlide, BrandGalleryItem } from "@/lib/brand";
import { collegeConfig as c } from "@/lib/collegeConfig";

export const collegeBrand: Brand = {
  mode: c.mode,
  name: c.name,
  shortName: c.shortName,
  site: c.site,
  tagline: c.tagline,
  heroTitle: c.heroTitle,
  heroBody: c.heroBody,
  topLinks: c.topLinks as BrandLink[],
  nav: c.nav as BrandLink[],
  applyLink: c.applyLink as BrandLink,
  facts: c.facts,
  quickLinks: c.quickLinks,
  overviewTitle: c.overviewTitle,
  overview: c.overview,
  footerGroups: c.footerGroups as { title: string; links: BrandLink[] }[],
  social: c.social as BrandLink[],
  noticesLink: c.noticesLink,
  logo: c.logo,
  slides: c.slides as BrandSlide[],
  gallery: c.gallery as BrandGalleryItem[],
  overviewImage: c.overviewImage as BrandImage,
};
