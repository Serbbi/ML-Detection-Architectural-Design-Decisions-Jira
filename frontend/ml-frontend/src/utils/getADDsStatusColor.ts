export type JobStatus = 'completed' | 'in-progress' | 'failed'

export function getADDsStatusColor(status: JobStatus) {
  switch (status) {
    case "completed":
      return "success";
    case "in-progress":
      return "warning";
    case "failed":
      return "error";
    default:
      return "info";
  }
}