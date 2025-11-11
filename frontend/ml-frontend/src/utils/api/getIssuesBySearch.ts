import { backendUrl } from "../../App";

function parseIssueResponse(issues: any) {
  return issues.map((issue: any) => ({
    id: issue.id,
    tags: !!issue.tags ? issue.tags : [],
    fields: {
      description: !!issue.description ? issue.description : "N/A",
      summary: !!issue.summary ? issue.summary : "N/A",
    },
    hasADDs: issue.has_add === true || issue.has_add === false? issue.has_add : "unclassified",
  }));
}

export async function getIssuesBySearch(
  searchTerms?: string,
  page: number = 1
) {

  try {
    const response = await fetch(
      `${backendUrl}/search?query=${encodeURIComponent(
        searchTerms ?? ""
      )}&page_query=${page}`
    );
    const data = await response.json();

    if (!Array.isArray(data)) {
      throw new Error("Expected an array in the API response");
    }
    return parseIssueResponse(data);
  } catch (error) {
    console.error("Error occurred while sending POST request: ", error);
    return undefined;
  }
}
