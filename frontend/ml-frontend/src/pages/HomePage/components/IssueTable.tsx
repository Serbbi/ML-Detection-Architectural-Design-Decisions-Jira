import {
  alpha,
  Box,
  Button,
  Chip,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Theme,
  Typography,
  useTheme,
} from "@mui/material";
import { IssueFormData } from "../schema/schema";
import { useState } from "react";
import VisibilityIcon from "@mui/icons-material/Visibility";
import { IssueDialog } from "./IssueDialog";

interface IssueTableProps {
  data: (IssueFormData & { hasADDs: true | false | "unclassified" })[];
  classifyIssues: (issuesToClassify: IssueFormData[]) => Promise<void>;
}

function displayTags(tags: string[], theme: Theme) {
  if (!tags) {
    <Chip
      label={"None"}
      style={{
        borderRadius: "4px",
        backgroundColor: theme.palette.action.disabled,
        color: "white",
      }}
    />;
  }

  return (
    <Box sx={{ gap: 1, display: "flex" }}>
      {tags.map((tag) => {
        return (
          <Chip
            key={tag}
            label={tag}
            style={{
              borderRadius: "4px",
              backgroundColor: theme.palette.action.disabled,
              color: "white",
            }}
          />
        );
      })}
    </Box>
  );
}

function getIssueChipColor(hasADDs: true | false | "unclassified") {
  switch (hasADDs) {
    case true:
      return "success";
    case false:
      return "error";
    case "unclassified":
      return "warning";
  }
}

export function IssueTable({ data, classifyIssues }: IssueTableProps) {
  const theme = useTheme();

  const [open, setOpen] = useState(false);
  const [row, setRow] = useState<undefined | IssueFormData>(undefined);

  function toggleDialog(row?: IssueFormData) {
    setRow(row);
    setOpen(!open);
  }

  return (
    <>
      {row && open && (
        <IssueDialog open={open} toggleOpen={toggleDialog} row={row} />
      )}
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
                Issue Id
              </TableCell>
              <TableCell sx={{ color: "white", fontWeight: "bold" }}>
                Description
              </TableCell>
              <TableCell sx={{ color: "white", fontWeight: "bold" }}>
                Summary
              </TableCell>
              <TableCell sx={{ color: "white", fontWeight: "bold" }}>
                Tags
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
            {data.length > 0 &&
              data.map((row, index) => {
                return (
                  <TableRow key={index}>
                    <TableCell sx={{ color: "white" }}>
                      {(row.id ?? "N/A").length > 15
                        ? (row.id ?? "N/A").slice(0, 15) + "..."
                        : row.id ?? "N/A"}
                    </TableCell>
                    <TableCell sx={{ color: "white" }}>
                      {row.fields.description.length > 15
                        ? row.fields.description.slice(0, 50) + "..."
                        : row.fields.description}
                    </TableCell>
                    <TableCell sx={{ color: "white" }}>
                      {row.fields.summary.length > 50
                        ? row.fields.summary.slice(0, 50) + "..."
                        : row.fields.summary}
                    </TableCell>
                    <TableCell sx={{ color: "white" }}>
                      {displayTags(row.tags, theme)}
                    </TableCell>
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
                        color={getIssueChipColor(row.hasADDs)}
                        style={{ minWidth: "80px" }}
                      />
                    </TableCell>
                    <TableCell sx={{ color: "white" }}>
                      <Box
                        sx={{
                          display: "flex",
                          flexDirectiom: "row",
                          gap: 1,
                          width: "100%",
                        }}
                      >
                        <Button
                          startIcon={<VisibilityIcon />}
                          onClick={() => toggleDialog(row)}
                          sx={{
                            color: "white",
                            backgroundColor: alpha(
                              theme.palette.common.white,
                              0.15
                            ),
                            "&:hover": {
                              backgroundColor: alpha(
                                theme.palette.common.white,
                                0.25
                              ),
                            },
                            pl: "30px",
                            pr: "30px",
                            textTransform: "none",
                          }}
                        >
                          View
                        </Button>
                        <Button
                          onClick={() => classifyIssues([row])}
                          sx={{
                            width: "100%",
                            textTransform: "none",
                            color: "white",
                            backgroundColor: alpha(
                              theme.palette.common.white,
                              0.15
                            ),
                            "&:hover": {
                              backgroundColor: alpha(
                                theme.palette.common.white,
                                0.25
                              ),
                            },
                          }}
                        >
                          {row.hasADDs === "unclassified"
                            ? "Classify"
                            : "Re-Classify"}
                        </Button>
                      </Box>
                    </TableCell>
                  </TableRow>
                );
              })}
            {data.length === 0 && (
              <TableRow>
                <TableCell sx={{ color: "white" }} colSpan={6}>
                  <Typography
                    color="white"
                    sx={{
                      height: "100%",
                      width: "100%",
                      display: "flex",
                      justifyContent: "center",
                    }}
                  >
                    No were issues found.
                  </Typography>
                </TableCell>
              </TableRow>
            )}
          </TableBody>
        </Table>
      </TableContainer>
    </>
  );
}
