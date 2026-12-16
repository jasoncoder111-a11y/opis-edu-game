import { PlaceholderScreen } from "../../components/PlaceholderScreen";
import { useParams } from "react-router";
export function PrincipleDetailScreen() {
  const { code } = useParams();
  return <PlaceholderScreen title="원칙 상세" screenId="FR-22" route="/principles/:code" params={{ code }} />;
}
