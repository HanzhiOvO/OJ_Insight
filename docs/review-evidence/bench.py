from pathlib import Path
for tool,test in [('db',"""
        let mut conn = open(Path::new(":memory:")).unwrap();
        replace_all_accounts(&mut conn,&[entry("codeforces","sample")]).unwrap();
        let mut data=remote("codeforces","sample");
        let s=data.submissions.pop().unwrap();
        for i in 0..10000 {
            let mut r=s.clone();
            r.submission_id=i.to_string(); r.problem_key=(i%4100).to_string();
            r.epoch_second-=i*5000; data.submissions.push(r);
        }
        for _ in 0..4 {
            data.replace_submissions=true;
            let t=std::time::Instant::now();
            assert_eq!(apply_remote(&mut conn, &data).unwrap(),(10000,0));
            let write=t.elapsed();
            let now=std::time::Instant::now();
            let ss=snapshot(&conn,None,None,None,"daily_unique",None,None,"Asia/Shanghai").unwrap();
            assert_eq!(ss.stats.solved,4100);
            eprintln!("WRITE {:?}, SNAPSHOT {:?}",write,now.elapsed());
        }
"""), ('xcpc',"""
        let mut html="<table>".to_string();
        for i in 0..100 {
            html.push_str(&format!(r#"<tr><td><a href="/contest/{i}">The 2025 ICPC Asia Nanjing Regional Contest</a></td><td>"#));
            for j in 0..12 {html.push_str(&format!(r#"<a href="/problem/{i}{j}" title="{}. Problem">X</a>"#, fallback_problem_index(j)));}
            html.push_str("</td></tr>");
        }
        html.push_str("</table>");
        for _ in 0..4 {
            let t=std::time::Instant::now();
            let pages=parse_category(&html);
            assert_eq!(pages.contests.len(),100);
            assert_eq!(pages.contests[0].problems.len(),12);
            eprintln!("PARSE {:?}",t.elapsed());
        }
""")]:
    f=Path('src-tauri/src')/tool/'mod.rs'
    block='    #[test]\n    #[ignore]\n    fn temporary_perf() {'+test+'    }\n'
    s=f.read_text()
    if block in s: s=s.replace(block,'')
    else: s=s.replace('    use super::*;\n','    use super::*;\n'+block,1)
    f.write_text(s)
