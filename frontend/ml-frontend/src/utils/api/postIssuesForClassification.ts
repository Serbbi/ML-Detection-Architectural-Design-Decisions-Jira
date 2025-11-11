import { backendUrl } from "../../App";

export async function postIssuesForClassification(payload: any[]) {
  try {
    const response = await fetch(`${backendUrl}/issue/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Error occurred while sending POST request: ", error);
    return undefined;
  }

}
