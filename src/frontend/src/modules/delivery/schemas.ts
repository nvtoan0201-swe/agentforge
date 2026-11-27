import { z } from "zod";

export const settingsSchema = z.object({
  status: z.enum(["ACTIVE", "PAUSED"]).optional(),
  welcomeMessage: z.string().min(1).max(300).optional(),
  allowedOrigins: z
    .array(z.string().regex(/^https:\/\/[a-z0-9.-]+(:[0-9]+)?$/))
    .max(10)
    .optional(),
  dailyMessageLimit: z.number().int().min(1).max(1000).optional(),
});

export const reviewSchema = z.object({
  rating: z.number().int().min(1).max(5),
  comment: z.string().max(1000).nullable().optional(),
});
