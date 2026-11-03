// "brand-college-module" is an alias set in next.config.js: the real /brand-college folder when the college brand
// is on and the folder exists, otherwise /brand-college-stub.ts.
declare module "brand-college-module" {
  import type { Brand } from "@/lib/brand";
  export const collegeBrand: Brand | null;
}
