// One shared source for the initial HTML and the interactive lesson.
// A visit downloads only the additional material for its chapter.
export async function withSession(lesson) {
  const { default: sessions } = await import(
    `./data/sessions/${lesson.chapter}.json`,
    { with: { type: "json" } }
  );
  const session = sessions[lesson.slug];
  if (!session) throw Error("Missing lesson material for " + lesson.slug);
  return {
    ...lesson,
    exercise: { ...lesson.exercise, ...session.coding },
    session,
  };
}
