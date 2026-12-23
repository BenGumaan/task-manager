/** The <option> elements of a <select>, from an object like { todo: 'To do' }. */
function OptionList({ labels }: { labels: Record<string, string> }) {
  return Object.entries(labels).map(([value, label]) => (
    <option key={value} value={value}>
      {label}
    </option>
  ))
}

export default OptionList
