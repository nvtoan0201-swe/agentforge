import { describe, expect, it } from "vitest";

import {
  builderProfileFormSchema,
  builderProfileToInput,
  displayNameFormSchema,
  passwordFieldSchema,
  registerFormSchema,
  resetPasswordFormSchema,
} from "@/modules/accounts/schemas";

describe("accounts schemas", () => {
  it("enforces password length, letter, and digit rules", () => {
    expect(passwordFieldSchema.safeParse("Short1").success).toBe(false);
    expect(passwordFieldSchema.safeParse("onlyletters").success).toBe(false);
    expect(passwordFieldSchema.safeParse("12345678").success).toBe(false);
    expect(passwordFieldSchema.safeParse("ValidPass1").success).toBe(true);
  });

  it("accepts client and builder registration roles including .test domains", () => {
    const parsed = registerFormSchema.safeParse({
      displayName: "Builder One",
      email: "builder1@agentforge.test",
      password: "Password123",
      role: "BUILDER",
    });
    expect(parsed.success).toBe(true);
  });

  it("requires at least 2 characters in the display name like the API", () => {
    const registration = {
      email: "client1@agentforge.test",
      password: "Password123",
      role: "CLIENT",
    } as const;
    expect(registerFormSchema.safeParse({ ...registration, displayName: " A " }).success).toBe(
      false,
    );
    expect(registerFormSchema.safeParse({ ...registration, displayName: "An" }).success).toBe(true);
    expect(displayNameFormSchema.safeParse({ displayName: "A" }).success).toBe(false);
    expect(displayNameFormSchema.safeParse({ displayName: "An" }).success).toBe(true);
  });

  it("checks matching confirmation on password reset", () => {
    const mismatch = resetPasswordFormSchema.safeParse({
      newPassword: "Password123",
      confirmPassword: "Password999",
    });
    expect(mismatch.success).toBe(false);
  });

  it("validates builder profile skills and https portfolio URLs", () => {
    const insecure = builderProfileFormSchema.safeParse({
      headline: "Support Agent Specialist",
      bio: "",
      skills: ["RAG"],
      portfolio: [
        {
          title: "Demo",
          description: "Test project",
          url: "http://example.com/insecure",
        },
      ],
    });
    expect(insecure.success).toBe(false);

    const valid = builderProfileFormSchema.parse({
      headline: "  Support Agent Specialist  ",
      bio: "   ",
      skills: ["RAG", "Escalation"],
      portfolio: [
        {
          title: "  Clinic Bot ",
          description: "  FAQ assistant ",
          url: "",
        },
      ],
    });
    expect(builderProfileToInput(valid)).toEqual({
      headline: "Support Agent Specialist",
      bio: null,
      skills: ["RAG", "Escalation"],
      portfolio: [
        {
          title: "Clinic Bot",
          description: "FAQ assistant",
          url: null,
        },
      ],
    });
  });
});
