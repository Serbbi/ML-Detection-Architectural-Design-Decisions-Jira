import {
  alpha,
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Typography,
  useTheme,
} from "@mui/material";
import { IssueFormData } from "../schema/schema";

interface Props {
  open: boolean;
  toggleOpen: () => void;
  row: IssueFormData;
}

export function IssueDialog({ open, toggleOpen, row }: Props) {
  const theme = useTheme();
  return (
    <Dialog open={open} onClose={toggleOpen} fullWidth>
      <Box
        sx={{
          backgroundColor: theme.palette.grey[900],
          color: "white",
        }}
      >
        <DialogTitle>Issue Details</DialogTitle>
        <DialogContent>
          <Box>
            <Typography variant="h6" sx={{ mb: 2 }}>
              <strong>ID:</strong> {row.id ?? "N/A"}
            </Typography>
            <Typography variant="body1" sx={{ mb: 2 }}>
              <strong>Description:</strong> {row.fields.description ?? "N/A"}
            </Typography>
            <Typography variant="body1" sx={{ mb: 2 }}>
              <strong>Summary:</strong> {row.fields.summary ?? "N/A"}
            </Typography>
            <Typography variant="body1" sx={{ mb: 2 }}>
              <strong>Tags:</strong> {row.tags ? row.tags.join(", ") : "N/A"}
            </Typography>
            <Typography variant="body1" sx={{ mb: 2 }}>
              <strong>Classification:</strong>{" "}
              {row.hasADDs === true
                ? "Has ADDs"
                : row.hasADDs === "unclassified"
                ? "Unknown"
                : "No ADDs"}
            </Typography>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button
            onClick={() => toggleOpen()}
            color="primary"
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
            Close
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  );
}
