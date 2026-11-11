import { z } from "zod";

export const proposalSchema = z.object({
  coverLetter: z
    .string()
    .trim()
    .min(20, "Write at least 20 characters.")
    .max(3000, "Use at most 3,000 characters."),
  priceCents: z
    .number()
    .int()
    .min(1, "Enter a price greater than zero.")
    .max(Number.MAX_SAFE_INTEGER),
  estimatedDays: z
    .number()
    .int()
    .min(1, "Enter at least one day.")
    .max(365, "Use at most 365 days."),
});
export type ProposalValues = z.infer<typeof proposalSchema>;
