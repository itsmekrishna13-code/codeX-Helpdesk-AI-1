// Used instead of /brand-college when that folder is absent or the college brand is off.
// Keeps imports resolvable so the build works with or without the real-name folder.
import type { Brand } from "@/lib/brand";

export const collegeBrand: Brand | null = null;
