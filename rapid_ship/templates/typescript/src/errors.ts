// A problem the user can fix, such as a bad setting or an unknown input value.
// When an error found the problem, pass it as the cause. Only the entry point
// handles a UsageError. Other code catches one only to throw a new one that
// adds context, with the caught error as its cause.
export class UsageError extends Error {
  readonly nextStep: string;
  constructor(problem: string, nextStep: string, options?: ErrorOptions) {
    super(`${problem}; ${nextStep}`, options);
    this.name = "UsageError";
    this.nextStep = nextStep;
  }
}
