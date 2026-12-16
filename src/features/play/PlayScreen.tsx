import { PlaceholderScreen } from "../../components/PlaceholderScreen";
import { useParams } from "react-router";
export function PlayScreen() {
  const { scenarioId } = useParams();
  return <PlaceholderScreen title="플레이" screenId="SCR-03~08" route="/play/:scenarioId" params={{ scenarioId }} />;
}
