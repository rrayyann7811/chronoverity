import Dashboard from "./Dashboard";
export const metadata = { title: "Evaluation" };
export default function Evaluation() {
  return (
    <main className="dashboard">
      <div className="kicker">Research ledger</div>
      <h1>Evaluation</h1>
      <Dashboard />
    </main>
  );
}
