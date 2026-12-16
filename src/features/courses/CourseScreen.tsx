import { PlaceholderScreen } from "../../components/PlaceholderScreen";
import { useParams } from "react-router";
export function CourseScreen() {
  const { courseId } = useParams();
  return <PlaceholderScreen title="코스" screenId="FR-20" route="/courses/:courseId" params={{ courseId }} />;
}
