export const formattedDate = (value: Date) =>
  new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(value);

type JobStatus = 'Not Started' | 'In Progress' | 'Completed';

/**
 * Calculates a job's duration and determines its execution status.
 * @returns [formattedDuration, status]
 */
export function getJobDurationAndStatus(
  startedAt: string | undefined | null,
  completedAt: string | undefined | null
): [string, JobStatus] {
  // Scenario 1: No start time means it hasn't started yet
  if (!startedAt) {
    return ['-', 'Not Started'];
  }

  // Determine status based on whether a completion timestamp exists
  const status: JobStatus = completedAt ? 'Completed' : 'In Progress';

  const startMs = new Date(startedAt).getTime();
  const endMs = completedAt ? new Date(completedAt).getTime() : new Date().getTime();

  const totalSeconds = Math.floor((endMs - startMs) / 1000);

  // Fallback if system clocks are slightly out of sync
  if (totalSeconds < 0) {
    return ['0s', status];
  }

  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;

  // Format rules (keeping 0 values intact, maxing out at hours)
  if (hours > 0) {
    return [`${hours}h ${minutes}m ${seconds}s`, status];
  }

  if (minutes > 0) {
    return [`${minutes}m ${seconds}s`, status];
  }

  return [`${seconds}s`, status];
}
