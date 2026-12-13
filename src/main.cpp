#include <Arduino.h>
#include <WiFi.h>
#include <mqtt_client.h>
#include <atomic>
#include "history.h"

History<120> history;
std::atomic<bool> connected(false);
std::atomic<int> ack(-1);
esp_mqtt_client_handle_t client;
String ssid,key,host,user,password,ca;
uint32_t boot,seq=0;
int pending=-1;
uint32_t sentSeq,sentAt;
void event(void*,esp_event_base_t,int32_t id,void *arg){
    auto e=(esp_mqtt_event_handle_t)arg;
    if(id==MQTT_EVENT_CONNECTED)connected=true;
    if(id==MQTT_EVENT_DISCONNECTED)connected=false;
    if(id==MQTT_EVENT_PUBLISHED)ack=e->msg_id;
    if(id==MQTT_EVENT_ERROR)Serial.println("MQTT error");
}
String field(){
    String s;
    while(s.length()<4096){
        if(!Serial.available()){delay(5);continue;}
        char c=Serial.read();
        if(c=='\n')return s;
        if(c!='\r')s+=c;
    }
    ESP.restart();return "";
}
void setup(){
    Serial.begin(115200);
    Serial.println("Provision");
    ssid=field();key=field();host=field();user=field();password=field();ca=field();
    ca.replace("|","\n");
    if(!ssid.length()||!host.length()||!ca.startsWith("-----BEGIN CERTIFICATE-----")||
       !ca.endsWith("-----END CERTIFICATE-----")||!user.length()||!password.length()){
        Serial.println("Invalid config");delay(2000);ESP.restart();
    }
    WiFi.persistent(false);
    WiFi.mode(WIFI_STA);
    WiFi.setAutoReconnect(true);
    WiFi.begin(ssid.c_str(),key.c_str());
    boot=esp_random();
    configTime(0,0,"pool.ntp.org","time.cloudflare.com");
    esp_mqtt_client_config_t cfg={};
    cfg.host=host.c_str();cfg.port=8883;cfg.transport=MQTT_TRANSPORT_OVER_SSL;
    cfg.cert_pem=ca.c_str();cfg.username=user.c_str();cfg.password=password.c_str();
    client=esp_mqtt_client_init(&cfg);
    if(!client||esp_mqtt_client_register_event(client,MQTT_EVENT_ANY,event,nullptr)!=ESP_OK)
        ESP.restart();
}
void loop(){
    static uint32_t last=0,retry=0;
    static bool started=false;
    uint32_t now=millis();
    if(now-last>=1000){
        last=now;
        unsigned values[5];
        for(auto &v:values)v=analogReadMilliVolts(34);
        history.push({seq++,now,median(values)});
    }
    if(WiFi.status()!=WL_CONNECTED){
        if(now-retry>=15000){WiFi.reconnect();retry=now;}
    }else if(!started&&time(nullptr)>1700000000){
        started=esp_mqtt_client_start(client)==ESP_OK;
        if(!started)delay(500);
    }
    if(pending>=0){
        if(ack.exchange(-1)==pending){
            if(history.front()&&history.front()->seq==sentSeq)history.pop();
            pending=-1;
        }else if(now-sentAt>=65000)pending=-1;
    }
    if(connected&&pending<0&&history.front()){
        const Sample s=*history.front();
        char msg[168];
        snprintf(msg,sizeof msg,"{\"boot\":%u,\"seq\":%u,\"ms\":%u,\"mv\":%u,\"dropped\":%u}",boot,s.seq,s.ms,s.mv,history.dropped);
        pending=esp_mqtt_client_enqueue(client,"edgelink/mk1/light",msg,0,1,0,true);
        sentSeq=s.seq;sentAt=now;
        if(pending<0)delay(200);
    }
    delay(10);
}
