import { Box, Button, Pagination, useTheme } from "@mui/material";
import SearchBar from "../../../components/SearchBar";
import { IssueTable } from "./IssueTable";
import DisplayPanel from "../../../components/DisplayPanel";
import { IssueFormData } from "../schema/schema";
import { useState } from "react";

interface Props {
  data: IssueFormData[];
  setData: (data: IssueFormData[]) => void;
  classifyIssues: (issuesToClassify: IssueFormData[]) => Promise<void>;
  fetchIssues: (
    searchTerm?: string,
    page?: number,
    resetPages?: boolean
  ) => void;
  currentPage: number;
}

export function IssueSearchPanel({
  data,
  fetchIssues,
  classifyIssues,
  currentPage,
}: Props) {
  const theme = useTheme();

  const [searchText, setSearchText] = useState<string>("");

  return (
    <DisplayPanel
      title="Search"
      description="You can search for any existing issues here."
      sx={{
        width: "auto",
        backgroundColor: theme.palette.grey[900],
        borderRadius: 2,
        overflow: "visible",
      }}
    >
      <Box
        sx={{
          display: "flex",
          justifyContent: "flex-start",
          flexDirection: "column",
          backgroundColor: theme.palette.grey[900],
          borderRadius: 2,
          alignItems: "center",
          gap: 2,
        }}
      >
        <Box
          sx={{
            display: "flex",
            flexDirection: "row",
            width: "100%",
            gap: 1,
          }}
        >
          <SearchBar
            sx={{ width: "80%" }}
            searchText={searchText}
            setSearchText={setSearchText}
          />
          <Button
            variant="contained"
            disableElevation
            sx={{ width: "20%", height: "100%" }}
            onClick={() => {
              if (searchText !== "" && searchText.length > 0) {
                fetchIssues(encodeURIComponent(searchText));
              }
            }}
          >
            Search
          </Button>
        </Box>
        <IssueTable data={data} classifyIssues={classifyIssues} />
        <Pagination
          count={10000}
          page={currentPage}
          siblingCount={1}
          boundaryCount={0}
          onChange={(_, page) => fetchIssues(searchText, page, false)}
          sx={{
            "& .MuiPaginationItem-root": {
              color: theme.palette.grey[100],
            },
          }}
        />
      </Box>
    </DisplayPanel>
  );
}
