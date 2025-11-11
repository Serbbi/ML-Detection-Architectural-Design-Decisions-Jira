import DisplayPanel from "../../../components/DisplayPanel";
import { JobTable } from "./JobTable";
import { Job } from "../HomePage";
import { IssueFormData } from "../schema/schema";

interface Props {
  jobs: Job[];
  classifyIssues: (issuesToClassify: IssueFormData[]) => Promise<void>;
  issues: IssueFormData[];
}

export default function JobPanel({ jobs, classifyIssues, issues }: Props) {
  return (
    <DisplayPanel
      collapsible
      title="Submitted Jobs"
      description="This panel shows classification jobs that have been submitted."
    >
      <JobTable data={jobs} classifyIssues={classifyIssues} issues={issues} />
    </DisplayPanel>
  );
}
