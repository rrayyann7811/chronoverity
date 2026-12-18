import { DocumentView } from "../Library";
type Props = { params: Promise<{ doc_id: string }> };
export async function generateMetadata({ params }: Props) {
  return {
    title: (await params).doc_id.replaceAll("-", " ") + " · Knowledge base",
  };
}
export default async function DocumentPage({ params }: Props) {
  const { doc_id } = await params;
  return <DocumentView key={doc_id} id={doc_id} />;
}
