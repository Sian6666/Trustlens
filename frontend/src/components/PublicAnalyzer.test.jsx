import React from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { PublicAnalyzer } from "./PublicAnalyzer.jsx";
import { api } from "../services/api.js";

vi.mock("../services/api.js", () => ({ api: vi.fn() }));

afterEach(() => cleanup());

describe("PublicAnalyzer", () => {
  it("sends the entered message and displays backend findings", async () => {
    const user = userEvent.setup();
    api.mockResolvedValue({
      assessment: "high",
      recommended_action: "Do not share an OTP.",
      rule_findings: [{ label: "otp", explanation: "Requests a one-time code." }],
      url_findings: [],
      disclaimer: "Automated checks can miss scams.",
    });
    render(<PublicAnalyzer onSignIn={() => {}} />);

    await user.type(screen.getByLabelText("Suspicious message or link"), "Bank OTP 123456");
    await user.click(screen.getByRole("button", { name: /check for scams/i }));

    await screen.findByRole("heading", { name: "High risk" });
    expect(api).toHaveBeenCalledWith("/submissions/analyze", expect.objectContaining({
      method: "POST",
      body: { content: "Bank OTP 123456" },
    }));
    expect(screen.getByText("Requests a one-time code.")).toBeInTheDocument();
    expect(screen.getByText("Do not share an OTP.")).toBeInTheDocument();
  });

  it("shows a backend error and clears the busy state", async () => {
    api.mockRejectedValue(new Error("Service unavailable"));
    render(<PublicAnalyzer onSignIn={() => {}} />);
    fireEvent.change(screen.getByLabelText("Suspicious message or link"), { target: { value: "Please check" } });
    fireEvent.click(screen.getByRole("button", { name: /check for scams/i }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Service unavailable");
    await waitFor(() => expect(screen.getByRole("button", { name: /check for scams/i })).toBeEnabled());
  });

  it("fills a sample without making an API request", async () => {
    const user = userEvent.setup();
    render(<PublicAnalyzer onSignIn={() => {}} />);
    await user.click(screen.getByRole("button", { name: /bank account is blocked/i }));
    expect(screen.getByLabelText("Suspicious message or link").value).toContain("OTP");
    expect(api).not.toHaveBeenCalled();
  });
});
