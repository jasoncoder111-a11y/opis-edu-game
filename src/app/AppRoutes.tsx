import { Route, Routes } from "react-router";
import { AppShell } from "./AppShell";
import { NotFoundScreen } from "./NotFoundScreen";
import { HomeScreen } from "../features/home/HomeScreen";
import { WelcomeScreen } from "../features/welcome/WelcomeScreen";
import { PlayScreen } from "../features/play/PlayScreen";
import { CollectionScreen } from "../features/collection/CollectionScreen";
import { CollectionDetailScreen } from "../features/collection/CollectionDetailScreen";
import { PrinciplesScreen } from "../features/principles/PrinciplesScreen";
import { PrincipleDetailScreen } from "../features/principles/PrincipleDetailScreen";
import { ArchiveScreen } from "../features/archive/ArchiveScreen";
import { ArchiveDetailScreen } from "../features/archive/ArchiveDetailScreen";
import { CourseScreen } from "../features/courses/CourseScreen";
import { SettingsScreen } from "../features/settings/SettingsScreen";
import { MapScreen } from "../features/map/MapScreen";
import { StageScreen } from "../features/stage/StageScreen";
import { AboutScreen } from "../features/about/AboutScreen";

/** docs/3-architecture.md 7.1절의 라우트 표. 라우터 종류(Browser/Memory)는 바깥에서 정한다 */
export function AppRoutes() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route path="/" element={<HomeScreen />} />
        <Route path="/welcome" element={<WelcomeScreen />} />
        <Route path="/play/:scenarioId" element={<PlayScreen />} />
        <Route path="/map" element={<MapScreen />} />
        <Route path="/stage/:stageId" element={<StageScreen />} />
        <Route path="/collection" element={<CollectionScreen />} />
        <Route path="/collection/:principleCode" element={<CollectionDetailScreen />} />
        <Route path="/principles" element={<PrinciplesScreen />} />
        <Route path="/principles/:code" element={<PrincipleDetailScreen />} />
        <Route path="/archive" element={<ArchiveScreen />} />
        <Route path="/archive/:incidentId" element={<ArchiveDetailScreen />} />
        <Route path="/courses/:courseId" element={<CourseScreen />} />
        <Route path="/settings" element={<SettingsScreen />} />
        <Route path="/about" element={<AboutScreen />} />
        <Route path="*" element={<NotFoundScreen />} />
      </Route>
    </Routes>
  );
}
