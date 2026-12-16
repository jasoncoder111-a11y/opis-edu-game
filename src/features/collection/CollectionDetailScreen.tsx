import { PlaceholderScreen } from "../../components/PlaceholderScreen";
import { useParams } from "react-router";
export function CollectionDetailScreen() {
  const { principleCode } = useParams();
  return <PlaceholderScreen title="도감 — 원칙" screenId="SCR-09" route="/collection/:principleCode" params={{ principleCode }} />;
}
