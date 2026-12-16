import { PlaceholderScreen } from "../../components/PlaceholderScreen";
import { useParams } from "react-router";
export function ArchiveDetailScreen() {
  const { incidentId } = useParams();
  return <PlaceholderScreen title="사건 상세" screenId="SCR-10" route="/archive/:incidentId" params={{ incidentId }} />;
}
