import { z } from "zod";

export const MESSAGE_MAX_LENGTH = 2000;
export const FEEDBACK_MAX_LENGTH = 2000;
export const NOTE_MAX_LENGTH = 2000;

export const chatMessageSchema = z.object({
  content: z
    .string()
    .trim()
    .min(1, "Enter a question.")
    .max(MESSAGE_MAX_LENGTH, `Questions can be at most ${MESSAGE_MAX_LENGTH} characters.`),
});

export const requestChangesSchema = z.object({
  feedback: z
    .string()
    .trim()
    .min(1, "Explain what should change.")
    .max(FEEDBACK_MAX_LENGTH, `Feedback can be at most ${FEEDBACK_MAX_LENGTH} characters.`),
});

export const projectNoteSchema = z.object({
  content: z
    .string()
    .trim()
    .min(1, "Write a note before sending.")
    .max(NOTE_MAX_LENGTH, `Notes can be at most ${NOTE_MAX_LENGTH} characters.`),
});

export type ChatMessageFormValues = z.infer<typeof chatMessageSchema>;
export type RequestChangesFormValues = z.infer<typeof requestChangesSchema>;
export type ProjectNoteFormValues = z.infer<typeof projectNoteSchema>;
