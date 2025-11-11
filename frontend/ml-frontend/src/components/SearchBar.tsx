import { alpha, Box, InputBase, SxProps, Theme, useTheme } from "@mui/material";
import SearchIcon from "@mui/icons-material/Search";

interface SearchBarProps {
  sx: SxProps<Theme>;
  setSearchText: (text: string) => void;
  searchText: string;
}

export default function SearchBar({
  sx,
  setSearchText,
  searchText,
}: SearchBarProps) {
  const theme = useTheme();

  const onChange = (event: any) => {
    setSearchText(event.target.value);
  };

  return (
    <Box sx={{ ...sx }}>
      <Box
        sx={{
          color: theme.palette.getContrastText(theme.palette.grey[700]),
          position: "relative",
          borderRadius: 1,
          backgroundColor: alpha(theme.palette.common.white, 0.15),
          width: "100%",
        }}
      >
        <Box
          sx={{
            position: "absolute",
            display: "flex",
            alignItems: "center",
            paddingLeft: 1,
            height: "100%",
            justifyContent: "center",
          }}
        >
          <SearchIcon />
        </Box>
        <InputBase
          value={searchText}
          onChange={onChange}
          placeholder="Search ADDs..."
          sx={{
            color: "inherit",
            width: "100%",
            "& .MuiInputBase-input": {
              padding: theme.spacing(1, 1, 1, 5),
            },
          }}
        />
      </Box>
    </Box>
  );
}
