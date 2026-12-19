using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Security.Cryptography;
using LibOrbisPkg.GP4;
using LibOrbisPkg.PFS;
using LibOrbisPkg.PKG;
using LibOrbisPkgTests;

public static class GroundCuphead104 {
    const string Id="EP8254-CUSA20469_00-CUPHEAD000000000";
    static string Hash(string path) {
        using var fd=File.OpenRead(path);
        return Convert.ToHexString(SHA256.HashData(fd));
    }
    static void Check(bool ok,string name) {
        if(!ok) throw new InvalidDataException(name);
    }
    const string Mod="Media/Modules/Il2CppUserAssemblies.prx";
    const string ExpectedModuleHash="D046BB9FF911CFBFA3D2D03913CFE1191696B73D68307DC56EB57B2784D99F8B";
    // Read only the six metadata files used in an update of this edition.
    static void Metadata(string path,string dir) {
        var entries=new Dictionary<EntryId,string> {
            { EntryId.NPBIND_DAT, "npbind.dat" },
            { EntryId.NPTITLE_DAT, "nptitle.dat" },
            { EntryId.ORIGIN_DELTAINFO_DAT, "origin-deltainfo.dat" },
            { EntryId.PARAM_SFO, "param.sfo" },
            { EntryId.CHANGEINFO__CHANGEINFO_XML, "changeinfo/changeinfo.xml" },
            { EntryId.TROPHY__TROPHY00_TRP, "trophy/trophy00.trp" }
        };
        using var source=File.OpenRead(path);
        var pkg=new PkgReader(source).ReadPkg();
        foreach (var pair in entries) {
            var entry=pkg.Metas.Metas.Single(i=>i.id==pair.Key);
            source.Position=entry.DataOffset;
            // The container pads stored entries to complete blocks. Emit only the logical bytes.
            var bytes=new byte[entry.Encrypted ? ((entry.DataSize+15u)&~15u) : entry.DataSize];
            source.ReadExactly(bytes);
            if (entry.Encrypted) bytes=Entry.Decrypt(bytes,pkg,entry);
            var output=Path.Combine(dir,"sce_sys",pair.Value);
            Directory.CreateDirectory(Path.GetDirectoryName(output));
            using var dst=new FileStream(output,FileMode.CreateNew,FileAccess.Write);
            dst.Write(bytes,0,checked((int)entry.DataSize));
        }
    }
    static readonly string[] extra = {"about/right.sprx", "region.changed", "trophy/trophy00.trp"};
    public static void Read(string pkg, string folder, bool dlc) {
        int count = 0;
        string root = Path.GetFullPath(folder)+Path.DirectorySeparatorChar;
        TestHelper.OpenPkgFilesystem(pkg,fs=>{
            foreach(var f in fs.GetURoot().GetAllFiles()) {
                string n=f.FullName.TrimStart('/');
                if(n.StartsWith("uroot/")) n=n.Substring(6);
                if(dlc) {
                    if(!n.EndsWith("/atlas_chaliceplane")) continue;
                    n="atlas_chaliceplane";
                } else if(!n.StartsWith("Media/") && !extra.Any(t=>n=="sce_sys/"+t)) {

                    continue;
                }
                string path=Path.GetFullPath(Path.Combine(root,n));
                if(!path.StartsWith(root,StringComparison.Ordinal) || n.Contains(':'))
                    throw new InvalidDataException("Invalid entry");
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                using(var dst=new FileStream(path,FileMode.CreateNew,FileAccess.Write)) {
                    if(f.size>0) using(var stream=f.GetView()) {
                        var buffer=new byte[65536];
                        for(long p=0;p<f.size;p+=buffer.Length) {
                            int len=(int)Math.Min(buffer.Length,f.size-p);
                            stream.Read(p,buffer,0,len);
                            dst.Write(buffer,0,len);
                        }
                    }
                }
                count++;
            }
        });
        Check(count==(dlc?1:227),"Incomplete package");
        if(!dlc) Metadata(pkg,folder);
    }
    static void Add(FSDir root,string name,string file,byte[] module) {
        var dir=root;
        var parts=name.Split('/');
        for(int i=0;i<parts.Length-1;i++) {
            var next=dir.Dirs.SingleOrDefault(d=>d.name==parts[i]);
            if(next==null) {
                next=new FSDir {name=parts[i],Parent=dir};
                dir.Dirs.Add(next);
            }
            dir=next;
        }
        var node = name==Mod
            ? new FSFile(dest => dest.Write(module,0,module.Length),parts.Last(),module.Length)
            : new FSFile(file);
        node.name=parts.Last();
        node.Parent=dir;
        dir.Files.Add(node);
    }
    public static void Run(string original,string source,string scratch,string output) {
        Check(Hash(original)=="BA60EBAD96C212510E4AAA83E74BDED7A370ADCE16AE3F89E920A8261D187AF9","Wrong base");
        var app=PatchBase.Read(original);
        Check(app.CheckCanPatch(Id)==null,"Base profile");
        var root=new FSDir();
        var files=new SortedDictionary<string,string>(StringComparer.Ordinal);
        foreach(var f in Directory.GetFiles(Path.Combine(source,"Media"),"*",SearchOption.AllDirectories)) {
            var name=Path.GetRelativePath(source,f).Replace('\\','/');
            files.Add(name,f);
        }
        Check(files.Count==225,"Wrong Media count");
        files["Media/level0"]=Path.Combine(scratch,"level0");
        files["Media/resources.assets"]=Path.Combine(scratch,"resources.assets");
        Check(Hash(files["Media/level0"])=="5CDC68159468143A508C006B3B62A665D059D42A1833DA562986ED8ACECCFB8F","Scene hash");
        Check(Hash(files["Media/resources.assets"])=="C7898C7867503862D3DF7BEF040A7F597C0D62DAB75954EE6DC5D328E1BF742B","Resource hash");
        var module=File.ReadAllBytes(Path.Combine(scratch,"Il2CppUserAssemblies.prx"));
        Check(Convert.ToHexString(SHA256.HashData(module))==ExpectedModuleHash,"Wrong module");
        const string mapView="Media/sharedassets3.assets";
        Check(Hash(files[mapView])=="3979FB203D4650FADDD89B50BA6DBADAE7CD72F1E686A37938B9C451D9199AD2","Original map UI");
        files[mapView]=Path.Combine(scratch,"sharedassets3.assets");
        Check(Hash(files[mapView])=="807EF8CDFEE9EB29BBE103FF07887154E67E2762532C45D4F5EE39E826FA832A","Expected map portraits and player sprites");
        const string view="Media/sharedassets8.assets";
        Check(Hash(files[view])=="86632C534CE82121B5F5729B66CAD892B7E0293D9EECF22EF9F9D0D0B51A0EDA","Original UI");
        files[view]=Path.Combine(scratch,"sharedassets8.assets");
        Check(Hash(files[view])=="BC2A40DA683D87B4E6F35DCC96058383B470D16516678182004F46C9D337E746","Expected pause UI");
        foreach(var name in new[]{"npbind.dat","nptitle.dat","origin-deltainfo.dat","param.sfo",
              "about/right.sprx","region.changed","changeinfo/changeinfo.xml","trophy/trophy00.trp"}) {
            files.Add("sce_sys/"+name,Path.Combine(source,"sce_sys",name));
        }
        const string flight="Media/sharedassets9.assets";
        Check(Hash(files[flight])=="2DE9E0CB303C09FED6060E390F16DE87E863ECFF7CF7FF0C7ED658CE4103200B","Original flight");
        files[flight]=Path.Combine(scratch,"sharedassets9.assets");
        Check(Hash(files[flight])=="EEF0070AC57D35E595217B531138F9A872C247E674AA2C985738FA4851F2A62F","Flight");
        foreach(var x in files) Add(root,x.Key,x.Value,module);
        {
            Check(!File.Exists(output),"Existing file");
            // Match the UTC creation time of the console-tested v1.04.1 package on every host.
            var releaseTime = new DateTime(2026, 12, 18, 23, 1, 20, DateTimeKind.Utc);
            var props=TestHelper.MakeProperties(ContentId:Id,VolumeType:VolumeType.pkg_ps4_patch,
                        RootDir:root,CreationDate:releaseTime,TimeStamp:releaseTime);
            props.BasePackage=original;
            new PkgBuilder(props).Write(output,msg=>Console.WriteLine(msg));
        }
        using(var file=File.OpenRead(output)){
            var pkg=new PkgReader(file).ReadPkg();
            var result=new PkgValidator(pkg,app).Validate(file).ToList();
            Console.WriteLine("Results: "+string.Join(", ",result.GroupBy(x=>x.Item2).Select(g=>g.Key+" "+g.Count())));
            foreach(var r in result.Where(x=>x.Item2!=PkgValidator.ValidationResult.Ok))
                Console.WriteLine(r.Item1.Name+" "+r.Item2);
            Check(result.Count==35 && result.All(x=>x.Item2==PkgValidator.ValidationResult.Ok),"Package validation");
        }
        TestHelper.OpenPkgFilesystem(output,fs=>{
            var seen=new HashSet<string>();
            var buffer=new byte[65536];
            foreach(var entry in fs.GetURoot().GetAllFiles()) {
                var name=entry.FullName.TrimStart('/');
                if(name.StartsWith("uroot/")) name=name.Substring(6);
                Check(files.ContainsKey(name) && seen.Add(name),"Unexpected file "+name);
                Check(new FileInfo(files[name]).Length==entry.size,"Length "+name);
                using var hash=IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
                if(entry.size>0) using(var stream=entry.GetView()) {
                    for(long start=0; start<entry.size; start+=buffer.Length) {
                        int n=(int)Math.Min(buffer.Length,entry.size-start);
                        stream.Read(start,buffer,0,n);
                        hash.AppendData(buffer,0,n);
                    }
                }
                Check(Convert.ToHexString(hash.GetHashAndReset())==(name==Mod?ExpectedModuleHash:Hash(files[name])),"Hash "+name);
            }
            Console.WriteLine("Recovered files "+seen.Count+"; game files "+seen.Count(n=>n.StartsWith("Media/")));
            Check(seen.Count==227 && seen.Count(n=>n.StartsWith("Media/"))==225 && seen.Contains("sce_sys/about/right.sprx"),"Files missing");
        });
        Console.WriteLine("Result "+new FileInfo(output).Length+" "+Hash(output));
    }
}
