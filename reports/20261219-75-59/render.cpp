#include "common.h"
#include "chat.h"
#include <fstream>
#include <iostream>
int main(int argc,char **argv) {
    if(argc!=10) return 2;
    auto params=llama_model_default_params();
    params.vocab_only=true;
    params.n_gpu_layers=0;
    auto model=llama_model_load_from_file(argv[1],params);
    if(!model) return 3;
    auto vocab=llama_model_get_vocab(model);
    auto tmpls=common_chat_templates_init(model,"");
    if(!tmpls) return 4;
    for(int i=2;i<argc;i++) {
        std::ifstream input(argv[i]);
        std::string text((std::istreambuf_iterator<char>(input)),{});
        if(text.empty()) return 5;
        common_chat_templates_inputs in;
        in.enable_thinking=false;
        in.chat_template_kwargs["enable_thinking"]="false";
        common_chat_msg msg;
        msg.role="user";
        msg.content=text;
        in.messages.push_back(msg);
        auto prompt=common_chat_templates_apply(tmpls.get(),in).prompt.str();
        auto ids=common_tokenize(vocab,prompt,true,true);
        std::ofstream out(std::string(argv[i])+".render");
        out<<prompt;
        if(!out.good()||ids.empty()) return 6;
        std::cout<<argv[i];
        for(auto id:ids) std::cout<<" "<<id;
        std::cout<<std::endl;
    }
    llama_model_free(model);
}
