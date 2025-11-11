import { Box, Button, TextField, useTheme } from "@mui/material";
import DisplayPanel from "../../../components/DisplayPanel";
import SendIcon from "@mui/icons-material/Send";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import {
  IssueFormData,
  IssueJSONFormData,
  IssueJSONSchema,
} from "../schema/schema";

interface Props {
  setData: (data: IssueFormData[]) => void;
  classifyIssues: (issuesToClassify: IssueFormData[]) => Promise<void>;
}

export default function IssuePanel({ setData, classifyIssues }: Props) {
  const theme = useTheme();
  const form = useForm<IssueJSONFormData>({
    resolver: zodResolver(IssueJSONSchema),
  });
  const { register } = form;

  const submitIssue = async () => {
    const parsedInput = form
      .getValues("issue")
      .replace(/ObjectId\('([^']+)'\)/g, '"$1"');

    let payload;

    try {
      payload = JSON.parse(parsedInput);
      if (payload._id) {
        payload.mbID = payload._id;
        delete payload._id;
      }
      if (!Array.isArray(payload)) {
        payload = [payload];
      }
    } catch (e) {
      console.error("Error parsing JSON: ", e);
      return;
    }

    await classifyIssues(payload);
  };

  return (
    <DisplayPanel
      collapsible
      title="Submit Issue"
      description="Insert new issue(s) to be submitted for model analysis."
    >
      <TextField
        id="outlined-textarea"
        placeholder="Insert issue..."
        multiline
        sx={{
          width: "100%",
          height: "100%",
          color: theme.palette.getContrastText(theme.palette.grey[700]),
          "& .MuiInputBase-input": {
            color: theme.palette.getContrastText(theme.palette.grey[700]),
            borderColor: theme.palette.getContrastText(theme.palette.grey[700]),
          },
          "& .MuiInputBase-root": {
            height: "100%",
            display: "flex",
            alignItems: "flex-start",
          },
          "& .MuiOutlinedInput-root": {
            "& fieldset": {
              height: "100%",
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
        {...register("issue")}
      />
      <Box sx={{ display: "flex", justifyContent: "flex-end" }}>
        <Button
          startIcon={<SendIcon />}
          variant="contained"
          disableElevation
          sx={{
            height: "100%",
          }}
          onClick={() => submitIssue()}
        >
          Submit
        </Button>
      </Box>
    </DisplayPanel>
  );
}
