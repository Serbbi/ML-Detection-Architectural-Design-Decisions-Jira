import {
  alpha,
  Button,
  Chip,
  CircularProgress,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
  useTheme,
} from "@mui/material";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import ErrorIcon from "@mui/icons-material/Error";
import {
  getADDsStatusColor,
  JobStatus,
} from "../../../utils/getADDsStatusColor";
import { Job } from "../HomePage";
import { IssueFormData } from "../schema/schema";

interface JobTableProps {
  data: Job[];
  classifyIssues: (issuesToClassify: IssueFormData[]) => Promise<void>;
  issues: IssueFormData[];
}

function InProgressLabel() {
  const theme = useTheme();

  return (
    <Chip
      label={"In Progress"}
      icon={<CircularProgress size={20} color="inherit" />}
      sx={{
        color: "white",
        backgroundColor: theme.palette.action.disabled,
        "& .MuiChip-icon": {
          marginLeft: "4px",
        },
      }}
    />
  );
}

function CompletedLabel() {
  const theme = useTheme();

  return (
    <Chip
      label={"Completed"}
      icon={<CheckCircleIcon color="inherit" />}
      sx={{
        color: "white",
        backgroundColor: theme.palette.action.disabled,
        "& .MuiChip-icon": {
          marginLeft: "4px",
        },
      }}
    />
  );
}

function FailedLabel() {
  const theme = useTheme();

  return (
    <Chip
      label={"Failed"}
      icon={<ErrorIcon color="inherit" />}
      sx={{
        color: "white",
        backgroundColor: theme.palette.action.disabled,
        "& .MuiChip-icon": {
          marginLeft: "4px",
        },
      }}
    />
  );
}

export function JobTable({ data, classifyIssues, issues }: JobTableProps) {
  function findIssueById(id: string) {
    const issue = issues.find((issue) => issue.id === id);
    if (issue) {
      classifyIssues([issue]);
    }
  }

  const getLabel = (status: JobStatus) => {
    switch (status) {
      case "completed":
        return <CompletedLabel />;
      case "in-progress":
        return <InProgressLabel />;
      case "failed":
        return <FailedLabel />;
    }
  };

  const theme = useTheme();

  return (
    <TableContainer
      component={Paper}
      sx={{
        width: "100%",
        borderRadius: "5px",
        backgroundColor: theme.palette.grey[800],
      }}
    >
      <Table aria-label="simple table">
        <TableHead>
          <TableRow>
            <TableCell sx={{ color: "white", fontWeight: "bold" }}>
              Status
            </TableCell>
            <TableCell sx={{ color: "white", fontWeight: "bold" }}>
              Issue Id
            </TableCell>
            <TableCell sx={{ color: "white", fontWeight: "bold" }}>
              Classification
            </TableCell>
            <TableCell sx={{ color: "white", fontWeight: "bold" }}>
              Actions
            </TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {data.map((row, index) => (
            <TableRow
              key={index}
              sx={{
                backgroundColor: alpha(
                  theme.palette[getADDsStatusColor(row.status)].main,
                  0.6
                ),
              }}
            >
              <TableCell sx={{ color: "white" }}>
                {getLabel(row.status)}
              </TableCell>
              <TableCell sx={{ color: "white" }}>{row.id}</TableCell>
              <TableCell sx={{ color: "white" }}>
                <Chip
                  label={
                    row.hasADDs === true
                      ? "Has ADDs"
                      : row.hasADDs === "unclassified"
                      ? "Unknown"
                      : "No ADDs"
                  }
                  size="small"
                  sx={{
                    background: theme.palette.action.disabled,
                    color: theme.palette.getContrastText(
                      theme.palette.action.disabled
                    ),
                  }}
                />
              </TableCell>
              <TableCell sx={{ color: "white" }}>
                <Button
                  disabled={row.status === "in-progress"}
                  onClick={() => findIssueById(row.id)}
                  sx={{
                    width: "100%",
                    textTransform: "none",
                    color: "white",
                    backgroundColor: alpha(theme.palette.common.white, 0.15),
                    "&:hover": {
                      backgroundColor: alpha(theme.palette.common.white, 0.25),
                    },
                  }}
                >
                  {row.hasADDs === "unclassified" ? "Classify" : "Re-Classify"}
                </Button>
              </TableCell>
            </TableRow>
          ))}
          {data.length === 0 && (
            <TableRow>
              <TableCell sx={{ color: "white" }} colSpan={4}>
                <Typography
                  color="white"
                  sx={{
                    height: "100%",
                    width: "100%",
                    display: "flex",
                    justifyContent: "center",
                  }}
                >
                  No jobs found.
                </Typography>
              </TableCell>
            </TableRow>
          )}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
