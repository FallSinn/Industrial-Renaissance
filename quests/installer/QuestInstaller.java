import com.google.gson.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.stream.*;

/** Standalone Java 8+ installer; creates a separate named BQ book, never changes the source or saves. */
public final class QuestInstaller {
    static final Gson GSON=new GsonBuilder().disableHtmlEscaping().setPrettyPrinting().create();
    static final String UTF="UTF-8";
    static String text(byte[] a){String s=new String(a,StandardCharsets.UTF_8); return s.startsWith("\uFEFF")?s.substring(1):s;}
    static JsonObject json(Path p)throws IOException{return JsonParser.parseString(text(Files.readAllBytes(p))).getAsJsonObject();}
    static String id(JsonObject o,String k){return o.get(k+"IDHigh:4").getAsString()+":"+o.get(k+"IDLow:4").getAsString();}
    static String id(JsonObject o){return id(o,"quest");}
    static int number(JsonObject o,String k){return o.get(k+":3").getAsInt();}
    static void require(boolean b,String message)throws IOException{if(!b)throw new IOException(message);}
    static void write(Path root,String rel,byte[] bytes)throws IOException{
        Path p=root.resolve(rel).normalize();require(p.startsWith(root),"Unsafe path: "+rel);
        Files.createDirectories(p.getParent());Files.write(p,bytes,StandardOpenOption.CREATE_NEW);
    }
    static byte[] bytes(JsonObject o){return (GSON.toJson(o)+"\n").getBytes(StandardCharsets.UTF_8);}
    static JsonObject location(List<JsonObject> points,String anchor,JsonObject pos)throws IOException{
        JsonObject src=null;for(JsonObject a:points)if(id(a).equals(anchor)){src=a;break;}
        if(src==null&&!points.isEmpty())src=Collections.min(points,Comparator.comparingInt((JsonObject a)->number(a,"y")).thenComparingInt(a->number(a,"x")));
        int x=src==null?96:number(src,"x"),y=src==null?96:number(src,"y");
        for(int r=1;r<=64;r++){
            List<int[]> offsets=new ArrayList<>();for(int a=-r;a<=r;a++)for(int b=-r;b<=r;b++)if(Math.max(Math.abs(a),Math.abs(b))==r)offsets.add(new int[]{a,b});
            offsets.sort(Comparator.comparingInt((int[] a)->a[0]*a[0]+a[1]*a[1]).thenComparingInt(a->-a[0]).thenComparingInt(a->-a[1]));
            for(int[] a:offsets){int u=x+72*a[0],v=y+72*a[1];if(u<0||v<0)continue;boolean clear=true;
                for(JsonObject p:points)if(!(u+48<=number(p,"x")||v+48<=number(p,"y")||u>=number(p,"x")+number(p,"sizeX")+12||v>=number(p,"y")+number(p,"sizeY")+12)){clear=false;break;}
                if(clear){pos.addProperty("sizeX:3",36);pos.addProperty("sizeY:3",36);pos.addProperty("x:3",u);pos.addProperty("y:3",v);return pos;}
            }
        }throw new IOException("No vacant bridge position");
    }
    static void profile(Path cfg)throws IOException{
        if(!Files.isRegularFile(cfg))return;
        Set<String> required=new HashSet<>(Arrays.asList("quests","recipes","logistics","heat","pressure",
            "rotary","cooling","settling","filter","chemical","catalyst","vacuum","storage","mining","atmosphere","assembly"));
        List<String> disabled=new ArrayList<>();
        for(String line:Files.readAllLines(cfg,StandardCharsets.UTF_8)){
            String[] kv=line.trim().split("\\s*=\\s*",2);
            if(kv.length!=2)continue;
            if(kv[0].startsWith("B:")&&required.contains(kv[0].substring(2))&&"false".equalsIgnoreCase(kv[1]))
                disabled.add(kv[0]);
            if(kv[0].equals("I:extractionPercent")&&kv[1].equals("0"))disabled.add(kv[0]);
        }
        require(disabled.isEmpty(),"Full GTIR quest book has unreachable tasks in "+cfg+" (disabled: "+disabled+")");
    }
    static void install(Path source,Path out,String lang,boolean check)throws IOException{
        source=source.toRealPath();out=out.toAbsolutePath().normalize();
        require(!Files.exists(out,LinkOption.NOFOLLOW_LINKS)&&!out.startsWith(source),"Choose new, separate output folder");
        require(Files.isDirectory(source.resolve("QuestLines"))&&Files.isDirectory(source.resolve("Quests")),"Expected split DefaultQuests folder");
        profile(source.getParent().getParent().resolve("gtir.cfg"));
        JsonObject payload;try(InputStream in=QuestInstaller.class.getResourceAsStream("/book-"+lang+".json")){
            require(in!=null,"Supported languages: en_US, uk_UA");payload=JsonParser.parseReader(new InputStreamReader(in,StandardCharsets.UTF_8)).getAsJsonObject();
        }
        JsonObject settings=json(source.resolve("QuestSettings.json"));require("3.1.0".equals(settings.get("format:8").getAsString())&&settings.has("betterquesting:10"),"Unexpected BetterQuesting format");
        JsonObject notes=payload.getAsJsonObject("notes"),files=payload.getAsJsonObject("files");
        Set<String> newIds=new HashSet<>();for(JsonElement e:payload.getAsJsonArray("ids"))newIds.add(e.getAsString());
        Set<String> existing=new HashSet<>(),lines=new HashSet<>(),annotated=new HashSet<>(),visited=new HashSet<>();
        Map<String,byte[]> entries=new LinkedHashMap<>();List<Path> paths;
        try(Stream<Path> stream=Files.walk(source)){paths=stream.collect(Collectors.toList());}
        for(Path p:paths){
            require(!Files.isSymbolicLink(p)&&p.toRealPath().startsWith(source),"Linked path: "+p);
            if(Files.isDirectory(p))continue;require(Files.isRegularFile(p),"Unexpected entry: "+p);
            String rel=source.relativize(p).toString().replace('\\','/');require(visited.add(rel.toLowerCase(Locale.ROOT)),"Path collision: "+rel);
            byte[] data=Files.readAllBytes(p);
            if(rel.startsWith("Quests/")&&rel.endsWith(".json")){
                JsonObject q=JsonParser.parseString(text(data)).getAsJsonObject();String key=id(q);
                require(existing.add(key)&&!newIds.contains(key),"Quest collision: "+rel);
                if(notes.has(key)){
                    JsonObject n=notes.getAsJsonObject(key),prop=q.getAsJsonObject("properties:10").getAsJsonObject("betterquesting:10"),icon=prop.getAsJsonObject("icon:10");
                    require("gregtech:gt.blockmachines".equals(icon.get("id:8").getAsString())&&icon.get("Damage:2").getAsInt()==n.get("meta").getAsInt(),"GTNH anchor differs: "+rel);
                    String desc=prop.get("desc:8").getAsString();require(!desc.contains("[GTIR]"),"Already installed: "+rel);
                    prop.addProperty("desc:8",desc+"\n\n[note][GTIR] "+n.get("text").getAsString()+"[/note]");data=bytes(q);annotated.add(key);
                }
            }else if(rel.startsWith("QuestLines/")&&rel.endsWith("/QuestLine.json")){
                String key=id(JsonParser.parseString(text(data)).getAsJsonObject(),"questLine");require(lines.add(key)&&!newIds.contains(key),"Chapter collision: "+rel);
            }
            entries.put(rel,data);
        }
        require(annotated.size()==notes.size(),"Required GTNH RC1 anchor quests missing");
        Set<String> orderIds=new HashSet<>();require(entries.containsKey("QuestLinesOrder.txt"),"Quest order is missing");
        String order=text(entries.get("QuestLinesOrder.txt"));for(String row:order.split("\\r?\\n"))if(row.contains(":"))orderIds.add(row.substring(0,row.indexOf(':')));
        String additions=payload.get("order").getAsString();for(String row:additions.split("\\n"))if(row.contains(":"))require(!orderIds.contains(row.substring(0,row.indexOf(':'))),"Chapter already in order");
        entries.put("QuestLinesOrder.txt",(order+(order.endsWith("\n")?"":"\n")+additions).getBytes(StandardCharsets.UTF_8));
        for(Map.Entry<String,JsonElement> e:files.entrySet()){require(visited.add(e.getKey().toLowerCase(Locale.ROOT)),"New file collision: "+e.getKey());entries.put(e.getKey(),bytes(e.getValue().getAsJsonObject()));}
        Map<String,List<JsonObject>> positions=new HashMap<>();
        for(JsonElement el:payload.getAsJsonArray("bridges")){
            JsonObject b=el.getAsJsonObject();String folder=b.get("folder").getAsString(),name=b.get("filename").getAsString();
            require(Files.isDirectory(source.resolve("QuestLines").resolve(folder)),"Missing chapter: "+folder);
            List<JsonObject> points=positions.get(folder);if(points==null){points=new ArrayList<>();try(DirectoryStream<Path> ds=Files.newDirectoryStream(source.resolve("QuestLines").resolve(folder),"*.json")){for(Path f:ds)if(!f.getFileName().toString().equals("QuestLine.json"))points.add(json(f));}positions.put(folder,points);}
            String q="Quests/"+folder+"/"+name,pos="QuestLines/"+folder+"/"+name;
            require(visited.add(q.toLowerCase(Locale.ROOT))&&visited.add(pos.toLowerCase(Locale.ROOT)),"Bridge collision: "+name);
            JsonObject point=location(points,b.get("anchor").getAsString(),b.getAsJsonObject("position"));points.add(point);
            entries.put(q,bytes(b.getAsJsonObject("quest")));entries.put(pos,bytes(point));
        }
        if(!check){Files.createDirectories(out.getParent());Path stage=Files.createTempDirectory(out.getParent(),".gtir-");
            try{for(Map.Entry<String,byte[]> e:entries.entrySet())write(stage,e.getKey(),e.getValue());Files.move(stage,out);}catch(IOException ex){throw new IOException("Nothing installed to the destination; partial staging directory: "+stage,ex);}
        }
        System.out.println((check?"Validated only":"Installed: "+out)+"; GTIR quests="+payload.get("count").getAsInt()+", chapters="+payload.get("chapters").getAsInt()+", base quests="+existing.size());
    }
    public static void main(String[] a){try{
        if(a.length<1||a.length>4)throw new IOException("Usage: java -jar gtir-quest-installer.jar <DefaultQuests> [en_US|uk_UA] [new-output-folder] [--check]");
        Path src=Paths.get(a[0]);String lang="en_US";Path out=null;boolean check=false;
        for(int i=1;i<a.length;i++)if(a[i].equals("--check"))check=true;else if(a[i].equals("en_US")||a[i].equals("uk_UA"))lang=a[i];else if(out==null)out=Paths.get(a[i]);else throw new IOException("Unexpected argument: "+a[i]);
        if(out==null)out=src.toAbsolutePath().getParent().resolve("saved_quests/GTIR");install(src,out,lang,check);
    }catch(Exception e){System.err.println("GTIR: "+e.getMessage());System.exit(1);}}
}
