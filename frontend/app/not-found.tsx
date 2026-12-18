import Link from "next/link";
export const metadata = { title: "Page not found" };
export default function Missing() {
  return (
    <main>
      <section className="paper">
        <div className="kicker">404 · Archive index</div>
        <h1>Page not found</h1>
        <p>This address doesn’t match an archive page.</p>
        <Link className="return" href="/knowledge">
          Browse the knowledge base
        </Link>
      </section>
    </main>
  );
}
