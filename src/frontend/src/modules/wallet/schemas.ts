import { z } from "zod";

/** Limits of POST /wallet/top-up (openapi.yaml): 1 to 1,000,000 cents per top-up. */
export const MIN_TOP_UP_CENTS = 1;
export const MAX_TOP_UP_CENTS = 1_000_000;

export const topUpSchema = z.object({
  amountCents: z
    .number({ error: "Enter an amount, for example 50.00." })
    .int()
    .min(MIN_TOP_UP_CENTS, "Enter at least $0.01.")
    .max(MAX_TOP_UP_CENTS, "You can add at most $10,000.00 at a time."),
});

export type TopUpForm = z.infer<typeof topUpSchema>;
