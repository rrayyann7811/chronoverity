import { afterEach, it, expect } from "vitest";
import { render, screen, cleanup, fireEvent } from "@testing-library/react";
import {
  AnswerText,
  citationParts,
  Decision,
  StatusStamp,
  statuses,
} from "../components/Verdict";
import { queryState, queryUrl } from "../lib/api";
import type { Evidence, StatusDecision } from "../lib/types";
afterEach(cleanup);
const notice = {
  id: 1,
  valid_from: "2019-07-01",
  valid_to: "2025-06-30",
  title: "Official rules",
  issuer: "Council",
  source_type: "official_policy",
  snippet: "Costs ₹500",
  answer_span: "₹500",
} as Evidence;
const decision: StatusDecision = {
  status: "CURRENT",
  source: "rules",
  rule_status: "CURRENT",
  confidence: 0.9,
  reasons: [],
};
statuses.forEach((status, i) =>
  it("explains " + status, () => {
    render(
      <StatusStamp decision={{ ...decision, status }} evidence={[notice]} />,
    );
    expect(screen.getByTestId("stamp").textContent).toBe(status);
    expect(
      screen.getByText(
        [
          "supports this",
          "expired on 30 Jun 2025",
          "1 Jul 2019 to 30 Jun 2025",
          "disagree",
          "key detail",
          "No relevant",
        ][i],
        { exact: false },
      ),
    ).toBeTruthy();
  }),
);
it("handles grouped and adjacent citations", () =>
  expect(citationParts("Fee [1, 2][3].")).toEqual(["Fee ", 1, 2, 3, "."]));
it("renders valid citations, highlights spans and flags failed claims", () => {
  render(
    <AnswerText
      answer="Fee [1][99]."
      claims={[
        {
          text: "Fee.",
          supported: false,
          evidence_id: 1,
          entailment: 0,
          kind: "factual",
          citation_repaired: false,
        },
      ]}
      evidence={[notice]}
    />,
  );
  fireEvent.focus(screen.getByRole("button", { name: "Citation 1" }));
  expect(screen.getByRole("tooltip").querySelector("mark")?.textContent).toBe(
    "₹500",
  );
  expect(screen.getAllByRole("button")).toHaveLength(1);
  expect(
    screen.getByTitle("Not supported by the cited notice").textContent,
  ).toBe("Fee");
});
it("round trips a share URL", () => {
  const question = "₹500 & 80% + fees?",
    as_of = "2025-06-30";
  expect(queryState(queryUrl(question, as_of).slice(1))).toEqual({
    question,
    as_of,
  });
});
it("omits probabilities without a classifier", () => {
  render(<Decision decision={decision} />);
  expect(screen.getByText(/probabilities unavailable/)).toBeTruthy();
  expect(screen.queryByRole("meter")).toBeNull();
});
it("renders six probabilities", () => {
  render(
    <Decision decision={{ ...decision, classifier_probs: { CURRENT: 1 } }} />,
  );
  expect(screen.getAllByRole("meter")).toHaveLength(6);
});
