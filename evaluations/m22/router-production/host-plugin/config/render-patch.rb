# Render the next profile patch on stdout. Parse YAML nodes only, never !!js.
require "psych"

ROW = "mygal-desktop-model-router"
START = "# >>> MyGal Model Router managed row"
STOP = "# <<< MyGal Model Router managed row"
BLANK = "# MyGal replaced a sole empty YAML array"
MANAGED = /^#{Regexp.escape(START)}\r?\n.*?^#{Regexp.escape(STOP)}\r?\n?/m

def read_rows(yaml)
  docs = Psych.parse_stream(yaml).children
  raise "Expected at most one profile patch document" if docs.length > 1
  root = docs.first&.root
  return [root, []] if root.nil? || (root.is_a?(Psych::Nodes::Scalar) && root.value.empty?)
  raise "Expected a profile patch list" unless root.is_a?(Psych::Nodes::Sequence)
  raise "Use the Config Editor for non-mapping rows" unless root.children.all? { |row| row.is_a?(Psych::Nodes::Mapping) }
  [root, root.children]
end

def row_id(row)
  row.children.each_slice(2) do |key, value|
    return value.value if key.respond_to?(:value) && key.value == "id" && value.respond_to?(:value)
  end
  nil
end

begin
  action, path = ARGV
  raise "Usage: render-patch.rb enable|disable|remove /path/to/cordis.patch.yml" unless ARGV.size == 2 &&
    %w[enable disable remove].include?(action)
  original = File.read(path, encoding: "UTF-8")
  raise "Managed block is incomplete or repeated" unless original.scan(/^#{Regexp.escape(START)}$/).size ==
    original.scan(MANAGED).size && original.scan(/^#{Regexp.escape(STOP)}$/).size == original.scan(MANAGED).size &&
    original.scan(MANAGED).size <= 1
  unchanged = original.sub(MANAGED, "")
  root, rows = read_rows(unchanged)
  raise "Remove or update the existing MyGal row in the Config Editor first" if rows.any? { |row| row_id(row) == ROW }

  if action == "remove"
    untouched = unchanged.sub(/^#{Regexp.escape(BLANK)}([ \t]*\r?\n|$)/, '[]\1')
    read_rows(untouched)
    print untouched
  else
    if root.is_a?(Psych::Nodes::Sequence) && rows.empty?
      raise "Use the Config Editor for a nonstandard empty sequence" unless unchanged.match?(/^\[\][ \t]*\r?$/)
      unchanged = unchanged.sub(/^\[\](?=[ \t]*\r?$)/, BLANK)
    end
    template = File.read(File.join(__dir__, "desktop-#{action}.yml"), encoding: "UTF-8")
    merged = unchanged.empty? || unchanged.end_with?("\n") ? unchanged : unchanged + "\n"
    merged += START + "\n" + template + STOP + "\n"
    _, merged_rows = read_rows(merged)
    raise "The resulting patch is not a single MyGal row plus the existing rows" unless
      merged_rows.size == rows.size + 1 && merged_rows.count { |row| row_id(row) == ROW } == 1
    print merged
  end
rescue Psych::SyntaxError, ArgumentError, RuntimeError, SystemCallError
  warn "MyGal patch unchanged. Check the arguments, file permissions and existing YAML in the Config Editor."
  exit 1
end
