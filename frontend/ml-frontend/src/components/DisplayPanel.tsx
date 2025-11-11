import {
  alpha,
  Box,
  IconButton,
  SxProps,
  Theme,
  Typography,
  useTheme,
} from "@mui/material";
import { useState } from "react";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import ExpandLessIcon from "@mui/icons-material/ExpandLess";

interface DisplayPanelProps {
  title: string;
  description?: string;
  children?: React.ReactNode | React.ReactNode[];
  collapsible?: boolean;
  sx?: SxProps<Theme>;
}

export default function DisplayPanel({
  title,
  description,
  children,
  collapsible = false,
  sx,
}: DisplayPanelProps) {
  const theme = useTheme();
  const [expanded, setExpanded] = useState(collapsible ? false : true);

  return (
    <Box
      sx={{
        display: "flex",
        flexDirection: "column",
        width: "50%",
        backgroundColor: theme.palette.grey[900],
        height: "fit-content",
        overflow: "hidden",
        p: 2,
        borderRadius: 2,
        gap: 1,
        ...sx,
      }}
    >
      <Box
        sx={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
        }}
      >
        <Typography
          variant="h3"
          color={theme.palette.getContrastText(theme.palette.grey[800])}
        >
          {title}
        </Typography>
        {collapsible && (
          <IconButton
            onClick={() => setExpanded((prev) => !prev)}
            size="large"
            sx={{
              color: theme.palette.getContrastText(theme.palette.grey[800]),
            }}
          >
            {expanded ? <ExpandLessIcon /> : <ExpandMoreIcon />}
          </IconButton>
        )}
      </Box>
      {description && (
        <Typography
          variant="body1"
          color={alpha(
            theme.palette.getContrastText(theme.palette.grey[600]),
            0.6
          )}
        >
          {description}
        </Typography>
      )}
      {expanded && children}
    </Box>
  );
}
