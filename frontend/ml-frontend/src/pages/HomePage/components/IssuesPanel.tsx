import { Box, Button, TextField, useTheme } from "@mui/material";
import DisplayPanel from "../../../components/DisplayPanel";
import CloudUploadIcon from "@mui/icons-material/CloudUpload";
import SendIcon from "@mui/icons-material/Send";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { IssuesFormData, IssuesSchema } from "../schema/schema";

export default function IssuesPanel() {
  const theme = useTheme();
  return (
    <DisplayPanel
      title="Issues"
      description="Insert multiple issues to be submitted for model analysis."
    >
      <TextField
        id="outlined-textarea"
        placeholder="Insert issues..."
        multiline
        rows={6}
        sx={{
          width: "100%",
          color: theme.palette.getContrastText(theme.palette.grey[700]),
          "& .MuiInputBase-input": {
            color: theme.palette.getContrastText(theme.palette.grey[700]),
            borderColor: theme.palette.getContrastText(theme.palette.grey[700]),
          },
          "& .MuiOutlinedInput-root": {
            "& fieldset": {
              borderColor: theme.palette.grey[700],
            },
            "&:hover fieldset": {
              borderColor: "white",
            },
            "&.Mui-focused fieldset": {
              borderColor: "white",
            },
          },
        }}
      />
      <Box sx={{ display: "flex", justifyContent: "space-between" }}>
        <Button
          startIcon={<SendIcon />}
          variant="contained"
          disableElevation
          sx={{
            height: "100%",
          }}
        >
          Submit
        </Button>
      </Box>
    </DisplayPanel>
  );
}
