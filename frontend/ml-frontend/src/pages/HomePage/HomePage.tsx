import {
  AppBar,
  Box,
  Stack,
  Typography,
  useTheme,
} from "@mui/material";
import IssuePanel from "./components/IssuePanel";
import { useState, useEffect } from "react";
import JobPanel from "./components/JobPanel";
import { IssueSearchPanel } from "./components/IssueSearchPanel";
import { IssueFormData } from "./schema/schema";
import { getIssuesBySearch } from "../../utils/api/getIssuesBySearch";
import { postIssuesForClassification } from "../../utils/api/postIssuesForClassification";
import { JobStatus } from "../../utils/getADDsStatusColor";
import { backendUrl } from "../../App";
import useWebSocket from "react-use-websocket";

export interface Job {
  id: string;
  status: JobStatus;
  hasADDs: true | false | "unclassified";
}

export default function HomePage() {
  const theme = useTheme();
  const [issues, setIssues] = useState<IssueFormData[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [currentPage, setCurrentPage] = useState(1);
  const {} = useWebSocket(`ws://${new URL(backendUrl).host}/ws/jobs`, {
    shouldReconnect: () => true,
    onMessage: (message) => {
      try {
        const updates: Job[] = JSON.parse(message.data, (_, value) => {
          if (value === "true") return true;
          if (value === "false") return false;
          return value;
        });
        setJobs((jobs) =>
          jobs.map((job) => {
            const update = updates.find((jobUpdate) => jobUpdate.id === job.id);
            return update ? { ...job, ...update } : job;
          })
        );
        fetchIssues(undefined, currentPage, false);
      } catch (error) {
        console.error("Error parsing websocket message data:", error);
      }
    },
  });

  function addJobs(newJobs: Job[]) {
    setJobs((prevJobs) => {
      const prev = [...prevJobs];
      newJobs.forEach((newJob) => {
        const i = prev.findIndex((job) => job.id === newJob.id);
        if (i !== -1) {
          prev.splice(i, 1);
        }
        prev.unshift(newJob);
      });

      return prev;
    });
  }

  const fetchIssues = async (
    searchTerm?: string | undefined,
    page: number = 1,
    resetPages: boolean = true
  ) => {
    const fetchedIssues = await getIssuesBySearch(
      searchTerm,
      resetPages ? 1 : page
    );
    setIssues(fetchedIssues ?? []);
    if (resetPages) {
      setCurrentPage(1);
    } else {
      setCurrentPage(page);
    }
  };

  const classifyIssues = async (issuesToClassify: IssueFormData[]) => {
    const validatedIssues = issuesToClassify.map((issue) => {
      const { hasADDs, tags, ...rest } = issue;
      return !!issue.id ? rest : { ...rest, id: "999" };
    });
    postIssuesForClassification(validatedIssues);
    addJobs(
      validatedIssues.map((issue) => ({
        id: issue.id ?? "999",
        status: "in-progress",
        hasADDs: "unclassified",
      }))
    );
  };

  //** Initial fetch */
  useEffect(() => {
    fetchIssues();
  }, []);

  return (
    <Box
      sx={{
        position: "relative",
        width: "100%",
        height: "100%",
      }}
    >
      <Stack
        sx={{
          position: "relative",
          zIndex: 10,
          flexDirection: "column",
          width: "100%",
          justifyContent: "center",
          overflow: "scroll",
        }}
      >
        <AppBar
          position="fixed"
          elevation={0}
          sx={{
            gap: 1,
            backgroundColor: theme.palette.grey[900],
            p: 1,
            pl: 2,
            pr: 2,
            display: "flex",
            flexDirection: "row",
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <Typography
            variant="h2"
            color={theme.palette.getContrastText(theme.palette.grey[800])}
          >
            ML-Ops
          </Typography>
        </AppBar>
        <Stack
          sx={{
            flexDirection: "column",
            height: "100%",
            width: "100%",
            justifyContent: "center",
            alignItems: "center",
            pt: "15%",
            pb: "10%",
            gap: 2,
            overflowY: "scroll",
          }}
        >
          <Box
            sx={{
              width: "80%",
              display: "flex",
              flexDirection: "column",
              gap: 2,
            }}
          >
            <Box
              sx={{
                flexDirection: "row",
                width: "auto",
                display: "flex",
                justifyContent: "center",
                gap: 1,
              }}
            >
              <IssuePanel
                setData={() => setIssues}
                classifyIssues={classifyIssues}
              />
              <JobPanel
                jobs={jobs}
                classifyIssues={classifyIssues}
                issues={issues}
              />
            </Box>
            <IssueSearchPanel
              fetchIssues={fetchIssues}
              data={issues}
              setData={() => setIssues}
              classifyIssues={classifyIssues}
              currentPage={currentPage}
            />
          </Box>
        </Stack>
      </Stack>
    </Box>
  );
}
