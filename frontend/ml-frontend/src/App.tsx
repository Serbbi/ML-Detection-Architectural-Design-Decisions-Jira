import "./App.css";
import { Stack, useTheme } from "@mui/material";
import HomePage from "./pages/HomePage/HomePage";

export const backendUrl = window.env?.BACKEND_URL || "localhost:8080";

function App() {
  const theme = useTheme();

  return (
    <Stack sx={{ backgroundColor: theme.palette.grey[800], minHeight: "100vh" }}>
      <HomePage />
    </Stack>
  );
}

export default App;
