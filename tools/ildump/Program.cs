// Static IL dumper: parses a .NET assembly as bytes (nothing is loaded or run)
// and prints the fields and method bodies of types whose name matches a filter.
using System.Collections.Immutable;
using System.Reflection;
using System.Reflection.Emit;
using System.Reflection.Metadata;
using System.Reflection.Metadata.Ecma335;
using System.Reflection.PortableExecutable;
using System.Text;

var path = args[0];
var filters = args.Skip(1).Select(a => a.ToLowerInvariant()).ToArray();
using var fs = File.OpenRead(path);
using var pe = new PEReader(fs);
var md = pe.GetMetadataReader();

var one = new OpCode[256]; var two = new OpCode[256];
foreach (var f in typeof(OpCodes).GetFields(BindingFlags.Public | BindingFlags.Static))
{
    var oc = (OpCode)f.GetValue(null);
    ushort v = (ushort)oc.Value;
    if (oc.Size == 1) one[v & 0xff] = oc; else two[v & 0xff] = oc;
}

string TypeName(EntityHandle h)
{
    switch (h.Kind)
    {
        case HandleKind.TypeDefinition:
            var td = md.GetTypeDefinition((TypeDefinitionHandle)h);
            var n = md.GetString(td.Name);
            var decl = td.GetDeclaringType();
            return decl.IsNil ? n : TypeName(decl) + "+" + n;
        case HandleKind.TypeReference:
            return md.GetString(md.GetTypeReference((TypeReferenceHandle)h).Name);
        case HandleKind.TypeSpecification: return "typespec";
        default: return h.Kind.ToString();
    }
}
string Tok(int token)
{
    try
    {
        int table = token >> 24;
        if (table == 0x70) return "\"" + md.GetUserString(MetadataTokens.UserStringHandle(token & 0xffffff)) + "\"";
        var h = (EntityHandle)MetadataTokens.Handle(token);
        switch (h.Kind)
        {
            case HandleKind.MethodDefinition:
                var m = md.GetMethodDefinition((MethodDefinitionHandle)h);
                return TypeName(m.GetDeclaringType()) + "::" + md.GetString(m.Name);
            case HandleKind.MemberReference:
                var mr = md.GetMemberReference((MemberReferenceHandle)h);
                return TypeName(mr.Parent) + "::" + md.GetString(mr.Name);
            case HandleKind.FieldDefinition:
                var fd = md.GetFieldDefinition((FieldDefinitionHandle)h);
                return TypeName(fd.GetDeclaringType()) + "::" + md.GetString(fd.Name);
            case HandleKind.MethodSpecification:
                var ms = md.GetMethodSpecification((MethodSpecificationHandle)h);
                return Tok(MetadataTokens.GetToken(ms.Method)) + "<>";
            case HandleKind.TypeDefinition:
            case HandleKind.TypeReference:
            case HandleKind.TypeSpecification:
                return TypeName(h);
        }
        return h.Kind.ToString();
    }
    catch (Exception e) { return "tok?" + token.ToString("x8") + " " + e.GetType().Name; }
}

foreach (var th in md.TypeDefinitions)
{
    var full = TypeName(th);
    if (filters.Length > 0 && !filters.Any(f => full.ToLowerInvariant().Contains(f))) continue;
    var td = md.GetTypeDefinition(th);
    Console.WriteLine("\n==================== TYPE " + md.GetString(td.Namespace) + "." + full);
    foreach (var fh in td.GetFields())
    {
        var fd = md.GetFieldDefinition(fh);
        var dv = fd.GetDefaultValue();
        Console.WriteLine("  FIELD " + md.GetString(fd.Name) + (dv.IsNil ? "" : "  (const)"));
    }
    foreach (var mh in td.GetMethods())
    {
        var m = md.GetMethodDefinition(mh);
        var name = md.GetString(m.Name);
        Console.WriteLine("\n  ---- METHOD " + full + "::" + name + "  rva=" + m.RelativeVirtualAddress.ToString("x"));
        if (m.RelativeVirtualAddress == 0) continue;
        if (name == "InitializeComponent" || name == "Dispose") { Console.WriteLine("    (skipped)"); continue; }
        MethodBodyBlock body;
        try { body = pe.GetMethodBody(m.RelativeVirtualAddress); } catch (Exception e) { Console.WriteLine("    body? " + e.Message); continue; }
        var il = body.GetILBytes();
        int i = 0;
        while (i < il.Length)
        {
            int start = i;
            OpCode oc;
            if (il[i] == 0xFE) { oc = two[il[i + 1]]; i += 2; } else { oc = one[il[i]]; i += 1; }
            string operand = "";
            switch (oc.OperandType)
            {
                case OperandType.InlineNone: break;
                case OperandType.ShortInlineBrTarget: operand = "-> IL_" + (i + 1 + (sbyte)il[i]).ToString("x4"); i += 1; break;
                case OperandType.ShortInlineI: operand = ((sbyte)il[i]).ToString(); i += 1; break;
                case OperandType.ShortInlineVar: operand = il[i].ToString(); i += 1; break;
                case OperandType.InlineVar: operand = BitConverter.ToUInt16(il, i).ToString(); i += 2; break;
                case OperandType.InlineBrTarget: operand = "-> IL_" + (i + 4 + BitConverter.ToInt32(il, i)).ToString("x4"); i += 4; break;
                case OperandType.InlineI: { int v = BitConverter.ToInt32(il, i); operand = v + " (0x" + v.ToString("x") + ")"; i += 4; break; }
                case OperandType.InlineI8: operand = BitConverter.ToInt64(il, i).ToString(); i += 8; break;
                case OperandType.ShortInlineR: operand = BitConverter.ToSingle(il, i).ToString(); i += 4; break;
                case OperandType.InlineR: operand = BitConverter.ToDouble(il, i).ToString(); i += 8; break;
                case OperandType.InlineSwitch: { int n = BitConverter.ToInt32(il, i); i += 4 + 4 * n; operand = "switch(" + n + ")"; break; }
                default: operand = Tok(BitConverter.ToInt32(il, i)); i += 4; break;
            }
            Console.WriteLine("    IL_" + start.ToString("x4") + " " + oc.Name + " " + operand);
        }
    }
}
