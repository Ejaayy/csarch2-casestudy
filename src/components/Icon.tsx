const paths = {
  alien:
    "M4 2h2v2H4zm10 0h2v2h-2zM6 4h8v2h2v2h2v6h-2v-2H4v2H2V8h2V6h2zm0 4v2h2V8zm6 0v2h2V8zM4 14h4v2H4zm8 0h4v2h-4z",
  muted:
    "M2 7h4l5-4v14l-5-4H2zm11 0 2-1 2 3 2-3 2 1-3 4 3 3-2 1-2-2-2 2-2-1 3-3z",
  sound: "M2 7h4l5-4v14l-5-4H2zm11-1h2v8h-2zm4-3h2v14h-2z",
  screen: "M2 2h6v2H4v4H2zm10 0h6v6h-2V4h-4zM2 12h2v4h4v2H2zm14 0h2v6h-6v-2h4z",
  pointer: "M4 1v15l4-4 3 6 3-2-3-5h6z",
};
export function Icon({ name }: { name: keyof typeof paths }) {
  return (
    <svg aria-hidden="true" viewBox="0 0 22 20" fill="currentColor">
      <path fillRule="evenodd" d={paths[name]} />
    </svg>
  );
}
