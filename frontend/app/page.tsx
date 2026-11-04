import { CollegeLanding } from "@/components/college/CollegeLanding";
import { Landing } from "@/components/home/Landing";
import { brand } from "@/lib/brand";

export default function HomePage() {
  return brand.mode === "college" ? <CollegeLanding /> : <Landing />;
}
