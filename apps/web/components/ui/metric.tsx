import { Icon } from "../icons";
import type { IconName } from "../icons";
import type { Tone } from "../../lib/format";
import { TONE_CLASSES } from "./badge";
import { Card } from "./card";

export function MetricCard({
  label,
  value,
  icon,
  tone = "muted",
}: {
  label: string;
  value: number | string;
  icon: IconName;
  tone?: Tone;
}): JSX.Element {
  return (
    <Card className="p-5">
      <div className="flex items-start justify-between">
        <span className={`grid h-9 w-9 place-items-center rounded-md border ${TONE_CLASSES[tone]}`}>
          <Icon name={icon} size={17} />
        </span>
      </div>
      <div className="mt-4 tnum font-mono text-3xl font-medium text-text">{value}</div>
      <div className="mt-1 text-[13px] text-muted">{label}</div>
    </Card>
  );
}
