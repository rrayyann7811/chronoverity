import { Library } from "./Library";
export const metadata = { title: "Knowledge base" };
export default async function Knowledge({
  searchParams,
}: {
  searchParams: Promise<{ topic?: string }>;
}) {
  return <Library topic={(await searchParams).topic} />;
}
