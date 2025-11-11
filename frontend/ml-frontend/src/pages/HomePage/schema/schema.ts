import { z } from "zod";

export const IssueSchema = z.object({
  id: z.string().optional(),
  tags: z.array(z.string()),
  fields: z.object({ summary: z.string(), description: z.string() }),
  hasADDs: z.union([z.literal(true), z.literal(false), z.literal("unclassified")]),
});

export type IssueFormData = z.infer<typeof IssueSchema>;

export const IssueJSONSchema = z.object({
  issue: z.string().refine(
    (iss) => {
      try {
        JSON.parse(iss);
        return true;
      } catch {
        console.log("Error parsing JSON");
        return false;
      }
    },
    {
      message: "Issue Must be a valid JSON object.",
    }
  ),
});

export type IssueJSONFormData = z.infer<typeof IssueJSONSchema>;

export const IssuesSchema = z.array(IssueSchema);

export type IssuesFormData = z.infer<typeof IssuesSchema>;
