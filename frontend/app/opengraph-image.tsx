import { ImageResponse } from "next/og";
export const size = { width: 1200, height: 630 };
export const alt =
  "ChronoVerity · A dated policy archive with verified citations";
export const contentType = "image/png";
export default function Image() {
  return new ImageResponse(
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        padding: 95,
        background: "#f5f2e9",
        color: "#192f32",
        borderTop: "18px solid #184c47",
      }}
    >
      <div
        style={{
          display: "flex",
          alignSelf: "flex-start",
          fontSize: 30,
          color: "#8c3827",
          border: "4px solid #8c3827",
          padding: "10px 20px",
          transform: "rotate(-3deg)",
        }}
      >
        POLICY ARCHIVE
      </div>
      <div style={{ fontSize: 130, letterSpacing: -6, marginTop: 36 }}>
        ChronoVerity
      </div>
      <div style={{ fontSize: 40, marginTop: 22 }}>
        Dated notices. Conflicting evidence. Verified citations.
      </div>
    </div>,
    size,
  );
}
