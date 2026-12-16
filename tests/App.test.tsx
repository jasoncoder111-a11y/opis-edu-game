import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import App from "../src/App";

describe("App 골격", () => {
  it("골격 문구를 보여 준다", () => {
    render(<App />);
    expect(screen.getByText("opis-edu-game 골격")).toBeInTheDocument();
  });
});
